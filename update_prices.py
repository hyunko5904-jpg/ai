import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

BASE_DIR = Path(__file__).resolve().parent
PRICES_PATH = BASE_DIR / "prices.json"
KST = timezone(timedelta(hours=9))
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch_page(market, page):
    url = f"https://m.stock.naver.com/api/stocks/marketValue/{market}?page={page}&pageSize=100"
    r = requests.get(url, headers=HEADERS, timeout=15)
    if r.status_code != 200 or not r.text.strip():
        return []
    return r.json().get("stocks", [])


def fetch_market_prices(market):
    # Fetch page 1 to know totalCount
    url = f"https://m.stock.naver.com/api/stocks/marketValue/{market}?page=1&pageSize=100"
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    data = r.json()
    total = int(data.get("totalCount", 0))
    stocks = list(data.get("stocks", []))
    total_pages = (total + 99) // 100

    if total_pages > 1:
        with ThreadPoolExecutor(max_workers=8) as ex:
            futs = [ex.submit(fetch_page, market, p) for p in range(2, total_pages + 1)]
            for fut in as_completed(futs):
                stocks.extend(fut.result())
    return stocks


def parse_eok(val):
    try:
        return int(str(val).replace(",", "").replace("+", "").strip())
    except Exception:
        return 0


def fetch_market_trend():
    """Fetch KOSPI & KOSDAQ index level and investor net buy (개인/외국인/기관/기타법인, 억원)."""
    result = {}
    for market in ["KOSPI", "KOSDAQ"]:
        info = {
            "price": "",
            "change": "",
            "rate": "",
            "bizdate": "",
            "personal": 0,
            "foreign": 0,
            "institutional": 0,
            "etc_corp": 0,
        }
        try:
            rb = requests.get(f"https://m.stock.naver.com/api/index/{market}/basic", headers=HEADERS, timeout=10)
            if rb.status_code == 200:
                bd = rb.json()
                info["price"] = str(bd.get("closePrice", ""))
                info["change"] = str(bd.get("compareToPreviousClosePrice", ""))
                info["rate"] = str(bd.get("fluctuationsRatio", ""))
        except Exception:
            pass
        try:
            rt = requests.get(f"https://m.stock.naver.com/api/index/{market}/trend", headers=HEADERS, timeout=10)
            if rt.status_code == 200:
                td = rt.json()
                p = parse_eok(td.get("personalValue", 0))
                f = parse_eok(td.get("foreignValue", 0))
                inst = parse_eok(td.get("institutionalValue", 0))
                etc = -(p + f + inst)
                info["bizdate"] = str(td.get("bizdate", ""))
                info["personal"] = p
                info["foreign"] = f
                info["institutional"] = inst
                info["etc_corp"] = etc
        except Exception:
            pass
        result[market] = info
    return result


def main():
    t0 = time.time()
    prices = {}
    for market in ["KOSPI", "KOSDAQ"]:
        for s in fetch_market_prices(market):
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
            # [marketCap(억원), closePrice, fluctuationsRatio, tradingValue(백만원)]
            prices[code] = [
                mv,
                str(s.get("closePrice", "")),
                str(s.get("fluctuationsRatio", "")),
                tv,
            ]

    market_trend = fetch_market_trend()

    payload = {
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
        "count": len(prices),
        "market_trend": market_trend,
        "prices": prices,
    }
    with open(PRICES_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Updated {PRICES_PATH} ({len(prices)} items + KOSPI/KOSDAQ trend) in {time.time()-t0:.1f}s at {payload['updated_at']}")


if __name__ == "__main__":
    main()
