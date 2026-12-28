import json
import re
import html
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

BASE_DIR = Path(__file__).resolve().parent
SEED_PATH = BASE_DIR / "krx_corps_seed.json"
MIN_STOCKS_GUARD = 2000
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://kind.krx.co.kr/",
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)


def fetch_kind_corplist():
    """Fetch official KOSPI and KOSDAQ listed companies from KRX KIND."""
    corps = {}
    for mkt_param, market_name in [("stockMkt", "KOSPI"), ("kosdaqMkt", "KOSDAQ")]:
        url = f"https://kind.krx.co.kr/corpgeneral/corpList.do?method=download&searchType=13&marketType={mkt_param}"
        try:
            r = SESSION.get(url, timeout=20)
            if r.status_code != 200:
                continue
            r.encoding = "euc-kr"
        except Exception as e:
            print(f"   [WARN] KIND fetch failed for {market_name}: {e}")
            continue
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, re.S)
        for row in rows[1:]:
            cols = [
                html.unescape(re.sub(r"<[^>]+>", "", c).strip())
                for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
            ]
            if len(cols) < 5:
                continue
            name, _, code, kind_ind, products = cols[0], cols[1], cols[2].zfill(6), cols[3], cols[4]
            listing_date = cols[5] if len(cols) > 5 else ""
            corps[code] = {
                "code": code,
                "name": name,
                "market": market_name,
                "kind_industry": kind_ind,
                "products": products,
                "listing_date": listing_date,
                "naver_industry": "",
                "themes": [],
                "market_cap": 0,  # 억원
                "price": "",
                "change_rate": "",
                "trading_value": 0,  # 백만원
            }
    return corps


def save_seed(corps):
    seed = {
        c: [v["name"], v["market"], v.get("kind_industry", ""), v.get("products", "")]
        for c, v in sorted(corps.items())
    }
    with open(SEED_PATH, "w", encoding="utf-8") as f:
        json.dump(seed, f, ensure_ascii=False, separators=(",", ":"))


def build_fallback_corps_from_seed_and_naver(mv_map, ind_map):
    """Fallback when KIND blocks overseas GitHub Actions IPs: use seed metadata + live Naver listings."""
    seed = {}
    if SEED_PATH.exists():
        with open(SEED_PATH, encoding="utf-8") as f:
            seed = json.load(f)

    corps = {}
    # 1. Keep active stocks from seed (filter out delisted ones no longer in Naver mv_map)
    for code, meta in seed.items():
        if mv_map and code not in mv_map:
            continue
        nv = mv_map.get(code, {})
        corps[code] = {
            "code": code,
            "name": nv.get("stockName") or meta[0],
            "market": nv.get("market") or meta[1],
            "kind_industry": meta[2],
            "products": meta[3],
            "listing_date": "",
            "naver_industry": "",
            "themes": [],
            "market_cap": 0,
            "price": "",
            "change_rate": "",
            "trading_value": 0,
        }

    # 2. Discover brand-new IPO common stocks & SPACs from Naver marketValue
    pref_suffixes = ("우", "우B", "우C", "1우", "2우B", "3우B")
    for code, nv in mv_map.items():
        if code in corps:
            continue
        if nv.get("stockEndType") != "stock":
            continue
        sname = nv.get("stockName", "")
        if not sname:
            continue
        # Exclude preferred shares (KIND lists 1 primary issue per company; code ending != '0' is usually preferred)
        if not code.endswith("0") and sname.endswith(pref_suffixes):
            continue
        if code in ind_map or "스팩" in sname or "리츠" in sname:
            corps[code] = {
                "code": code,
                "name": sname,
                "market": nv.get("market", "KOSDAQ"),
                "kind_industry": ind_map.get(code, ""),
                "products": "",
                "listing_date": "",
                "naver_industry": "",
                "themes": [],
                "market_cap": 0,
                "price": "",
                "change_rate": "",
                "trading_value": 0,
            }
    return corps


def fetch_naver_market_values():
    """Fetch market cap and price for all KOSPI & KOSDAQ stocks."""
    mv_map = {}
    for market in ["KOSPI", "KOSDAQ"]:
        page = 1
        while True:
            url = f"https://m.stock.naver.com/api/stocks/marketValue/{market}?page={page}&pageSize=100"
            r = SESSION.get(url, timeout=15)
            if r.status_code != 200 or not r.text.strip():
                break
            data = r.json()
            stocks = data.get("stocks", [])
            if not stocks:
                break
            for s in stocks:
                code = s.get("itemCode", "")
                if not code:
                    continue
                mv_str = str(s.get("marketValue", "0")).replace(",", "")
                try:
                    mv = int(float(mv_str))
                except Exception:
                    mv = 0
                tv_str = str(s.get("accumulatedTradingValue", "0")).replace(",", "")
                try:
                    tv = int(float(tv_str))
                except Exception:
                    tv = 0
                mv_map[code] = {
                    "market_cap": mv,
                    "price": str(s.get("closePrice", "")),
                    "change_rate": str(s.get("fluctuationsRatio", "")),
                    "trading_value": tv,
                    "stockEndType": s.get("stockEndType", ""),
                    "stockName": s.get("stockName", ""),
                    "market": market,
                }
            if len(stocks) < 100:
                break
            page += 1
    return mv_map


def fetch_group_stocks(group_type, no, name):
    """Fetch all stock codes belonging to a Naver industry or theme."""
    codes = []
    page = 1
    while True:
        url = f"https://m.stock.naver.com/api/stocks/{group_type}/{no}?page={page}&pageSize=100"
        try:
            r = SESSION.get(url, timeout=15)
            if r.status_code != 200 or not r.text.strip():
                break
            stocks = r.json().get("stocks", [])
            if not stocks:
                break
            for s in stocks:
                c = s.get("itemCode")
                if c:
                    codes.append(c)
            if len(stocks) < 100:
                break
            page += 1
        except Exception:
            break
    return no, name, codes


def fetch_all_industries():
    r = SESSION.get("https://m.stock.naver.com/api/stocks/industry?page=1&pageSize=100", timeout=15)
    groups = [g for g in r.json().get("groups", []) if g["no"] != 25]  # exclude 기타 (mostly ETFs)
    code_to_ind = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(fetch_group_stocks, "industry", g["no"], g["name"]) for g in groups]
        for fut in as_completed(futs):
            _, name, codes = fut.result()
            for c in codes:
                code_to_ind[c] = name
    return code_to_ind


SELECTED_THEME_IDS = {
    # 2차전지
    64: "2차전지",
    449: "2차전지(생산)",
    446: "2차전지(소재/부품)",
    445: "2차전지(장비)",
    472: "2차전지(전고체)",
    503: "2차전지(LFP)",
    579: "2차전지(나트륨이온)",
    500: "폐배터리",
    523: "리튬",
    329: "ESS",
    # 친환경
    191: "태양광에너지",
    188: "풍력에너지",
    386: "수소에너지",
    559: "연료전지(SOFC)",
    152: "탄소배출권/CCUS",
    197: "폐기물처리",
    184: "수자원",
    581: "탈플라스틱/친환경",
    # 반도체 & 소부장
    155: "반도체 대표주",
    307: "시스템반도체",
    533: "전력반도체",
    536: "HBM",
    556: "뉴로모픽 반도체",
    576: "AI반도체",
    12: "반도체 장비",
    14: "반도체 재료/부품",
    608: "반도체 기판",
    545: "온디바이스 AI",
    # 로봇
    505: "로봇(산업용/협동)",
    587: "휴머노이드/피지컬AI",
    99: "지능형로봇/AI",
    # 보안
    55: "정보보안",
    234: "물리보안",
    426: "양자암호/양자컴퓨팅",
    # AI/클라우드
    276: "클라우드",
    529: "AI 챗봇",
    619: "데이터센터",
    # 방산/우주
    144: "방위산업",
    349: "드론",
    462: "UAM",
    # 전력/원전
    123: "전력설비",
    178: "전선",
    205: "원자력발전",
    401: "원전해체",
    229: "스마트그리드",
    # 조선/해운
    30: "조선",
    94: "조선기자재",
    36: "해운",
    # 바이오/헬스케어
    540: "비만치료제",
    543: "의료AI",
    241: "바이오시밀러",
    175: "의료기기",
    # 모빌리티
    227: "전기차",
    362: "자율주행",
    514: "전기차충전",
    # 소비/엔터
    110: "화장품",
    128: "엔터테인먼트",
    42: "게임",
    # 희토류
    298: "희토류(희귀금속)",
}


SKIP_THEME_IDS = {
    228,  # 국내 상장 중국기업
    284,  # 기업인수목적회사(SPAC)
    567,  # 밸류업(24년 기업가치 제고계획 발표)
    568,  # 코리아 밸류업 지수
    571,  # 밸류업(25년 기업가치 제고계획 발표)
    614,  # S7(삼성전자/SK하이닉스 등)
}

CUSTOM_THEME_CODES = {
    # 지역화폐 핵심주 명시 보장 (코나아이, 쿠콘, 갤럭시아머니트리, 유라클, 웹케시)
    "지역화폐": ["052400", "294570", "094480", "088340", "053580"],
    # 희토류 핵심주 보강 (네이버 T298 17종목 + 포스코인터내셔널, 포스코엠텍)
    "희토류(희귀금속)": ["047050", "009520"],
    # 로봇/휴머노이드 보강 (비에이치)
    "휴머노이드/피지컬AI": ["090460"],
    # 의료AI 핵심주 보강 (네이버 T543 28종목 + GC메디아이, 프로티나, 메쥬, 토모큐브, 보로노이, 마크로젠, 지니너스, 아이엠비디엑스, 아이빔테크놀로지, 큐리오시스, 비트컴퓨터)
    "의료AI": [
        "032620",  # GC메디아이
        "468530",  # 프로티나
        "0088M0",  # 메쥬
        "475960",  # 토모큐브
        "310210",  # 보로노이
        "038290",  # 마크로젠
        "389030",  # 지니너스
        "461030",  # 아이엠비디엑스
        "460470",  # 아이빔테크놀로지
        "494120",  # 큐리오시스
        "032850",  # 비트컴퓨터
    ],
}


def fetch_selected_themes():
    """Fetch ALL official Naver Finance themes (preserving canonical names in SELECTED_THEME_IDS)."""
    extra = {}
    for p in range(1, 20):
        rt = SESSION.get(f"https://m.stock.naver.com/api/stocks/theme?page={p}&pageSize=50", timeout=15)
        if rt.status_code != 200 or not rt.text.strip():
            break
        gs = rt.json().get("groups", [])
        if not gs:
            break
        for g in gs:
            no = g["no"]
            name = g["name"].strip()
            if no in SKIP_THEME_IDS or name.startswith("밸류업("):
                continue
            if no not in SELECTED_THEME_IDS:
                extra[no] = name

    all_t = {**SELECTED_THEME_IDS, **extra}
    code_to_themes = {}
    with ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(fetch_group_stocks, "theme", no, name) for no, name in all_t.items()]
        for fut in as_completed(futs):
            _, name, codes = fut.result()
            for c in codes:
                code_to_themes.setdefault(c, []).append(name)

    for t_name, codes in CUSTOM_THEME_CODES.items():
        for c in codes:
            code_to_themes.setdefault(c, []).append(t_name)

    return code_to_themes


def main():
    t0 = time.time()
    print("1. Fetching KIND corpList (KOSPI + KOSDAQ)...")
    corps = fetch_kind_corplist()
    print(f"   KIND direct total: {len(corps)}")

    print("2. Fetching Naver marketValue...")
    mv_map = fetch_naver_market_values()
    print(f"   Naver marketValue total: {len(mv_map)}")

    print("3. Fetching Naver industries (78 groups)...")
    ind_map = fetch_all_industries()
    print(f"   Naver industry mapped codes: {len(ind_map)}")

    if len(corps) >= MIN_STOCKS_GUARD:
        save_seed(corps)
        print(f"   Saved fresh seed ({len(corps)} stocks) -> {SEED_PATH.name}")
    else:
        print("   [FALLBACK] KIND returned insufficient rows (overseas IP block). Syncing from seed + Naver live...")
        corps = build_fallback_corps_from_seed_and_naver(mv_map, ind_map)
        if len(corps) >= MIN_STOCKS_GUARD:
            save_seed(corps)
        print(f"   Fallback synced total: {len(corps)} (KOSPI={sum(1 for x in corps.values() if x['market']=='KOSPI')}, KOSDAQ={sum(1 for x in corps.values() if x['market']=='KOSDAQ')})")

    if len(corps) < MIN_STOCKS_GUARD:
        raise RuntimeError(f"Safety abort: collected only {len(corps)} stocks (< {MIN_STOCKS_GUARD}). Refusing to overwrite data!")

    print("4. Fetching Naver themes...")
    theme_map = fetch_selected_themes()
    print(f"   Naver theme mapped codes: {len(theme_map)}")

    # Merge
    for code, item in corps.items():
        if code in mv_map:
            item["market_cap"] = mv_map[code]["market_cap"]
            item["price"] = mv_map[code]["price"]
            item["change_rate"] = mv_map[code]["change_rate"]
            item["trading_value"] = mv_map[code]["trading_value"]
        if code in ind_map:
            item["naver_industry"] = ind_map[code]
        if code in theme_map:
            item["themes"] = sorted(set(theme_map[code]))

    out_path = BASE_DIR / "krx_raw_data.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(list(corps.values()), f, ensure_ascii=False, indent=1)

    print(f"Done in {time.time()-t0:.1f}s -> saved {len(corps)} stocks to {out_path}")


if __name__ == "__main__":
    main()
