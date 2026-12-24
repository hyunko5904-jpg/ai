import json
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "krx_raw_data.json"
OUT_HTML = BASE_DIR / "index.html"
KST = timezone(timedelta(hours=9))

SECTOR_META = [
    ("반도체", "반도체 설계·메모리·파운드리·시스템·AI반도체", "#3b82f6", False),
    ("반도체 소부장", "반도체 장비·소재·부품·후공정·기판", "#60a5fa", False),
    ("2차전지", "배터리 셀·양극재·음극재·전해질·분리막·장비·전고체·폐배터리", "#10b981", True),
    ("친환경·신재생", "태양광·풍력·수소/연료전지·폐기물·수처리·탄소중립·탈플라스틱", "#22c55e", True),
    ("IT·AI·소프트웨어", "AI·클라우드·데이터센터·소프트웨어·IT서비스·플랫폼·통신", "#8b5cf6", False),
    ("보안", "정보보안·사이버보안·물리보안·양자암호", "#a855f7", False),
    ("로봇·자동화", "휴머노이드·협동로봇·산업용로봇·스마트팩토리·부품", "#06b6d4", False),
    ("바이오·헬스케어", "제약·신약·바이오시밀러·CDMO·의료기기·진단·디지털헬스", "#ec4899", False),
    ("전자·디스플레이·부품", "디스플레이·OLED·PCB·카메라모듈·핸드셋·가전·통신장비", "#0ea5e9", False),
    ("자동차·모빌리티", "완성차·자동차부품·자율주행·전기차부품·타이어", "#f59e0b", False),
    ("방산·우주항공", "방위산업·무기체계·우주항공·위성·드론", "#ef4444", False),
    ("조선·해운·운송", "조선·조선기자재·해운·항공·물류·택배", "#0284c7", False),
    ("전력·원자력·에너지", "전력기기·변압기·전선·원자력·SMR·정유·유틸리티", "#eab308", False),
    ("화학·철강·소재", "석유화학·정밀화학·철강·비철금속·제지·포장재", "#64748b", False),
    ("건설·기계·산업재", "건설·건자재·시멘트·기계·중장비·상사·서비스", "#78716c", False),
    ("금융·지주·리츠", "은행·증권·보험·카드·VC·지주사·리츠·부동산", "#6366f1", False),
    ("화장품·패션·소비재", "화장품·K-뷰티·의류·유통·백화점·가구·교육", "#f43f5e", False),
    ("음식료·농수산", "식품·K-푸드·음료·주류·담배·사료·농수산", "#fb923c", False),
    ("엔터·게임·미디어·레저", "엔터테인먼트·게임·방송·콘텐츠·광고·여행·호텔·카지노", "#d946ef", False),
    ("스팩(SPAC)", "기업인수목적회사(SPAC)", "#94a3b8", False),
]

EXPLICIT_SECTOR = {
    # 반도체
    "005930": "반도체",          # 삼성전자
    "000660": "반도체",          # SK하이닉스
    "000990": "반도체",          # DB하이텍
    "042700": "반도체 소부장",   # 한미반도체
    "403870": "반도체 소부장",   # HPSP
    "058470": "반도체 소부장",   # 리노공업
    "240810": "반도체 소부장",   # 원익IPS
    "039030": "반도체 소부장",   # 이오테크닉스
    "357780": "반도체 소부장",   # 솔브레인
    "036930": "반도체 소부장",   # 주성엔지니어링
    "095340": "반도체 소부장",   # ISC
    "007660": "반도체 소부장",   # 이수페타시스
    # 2차전지
    "373220": "2차전지",         # LG에너지솔루션
    "006400": "2차전지",         # 삼성SDI
    "247540": "2차전지",         # 에코프로비엠
    "086520": "2차전지",         # 에코프로
    "003670": "2차전지",         # 포스코퓨처엠
    "066970": "2차전지",         # 엘앤에프
    "348370": "2차전지",         # 엔켐
    "096770": "2차전지",         # SK이노베이션
    "361610": "2차전지",         # SK아이이테크놀로지
    "020150": "2차전지",         # 롯데에너지머티리얼즈
    "005070": "2차전지",         # 코스모신소재
    "005420": "2차전지",         # 코스모화학
    "278280": "2차전지",         # 천보
    "137400": "2차전지",         # 피엔티
    "365340": "2차전지",         # 성일하이텍
    "450080": "2차전지",         # 에코프로머티
    "001570": "2차전지",         # 금양
    # 친환경·신재생
    "383310": "친환경·신재생",   # 에코프로에이치엔
    "009830": "친환경·신재생",   # 한화솔루션
    "112610": "친환경·신재생",   # 씨에스윈드
    "336260": "친환경·신재생",   # 두산퓨얼셀
    "010060": "친환경·신재생",   # OCI홀딩스
    "456040": "친환경·신재생",   # OCI
    "322000": "친환경·신재생",   # HD현대에너지솔루션
    "475150": "친환경·신재생",   # SK이터닉스
    "018000": "친환경·신재생",   # 유니슨
    "060150": "친환경·신재생",   # 인선이엔티
    "067900": "친환경·신재생",   # 와이엔텍
    "288620": "친환경·신재생",   # 에스퓨얼셀
    "083420": "친환경·신재생",   # 그린케미칼
    "100130": "친환경·신재생",   # 동국S&C
    "297090": "친환경·신재생",   # 씨에스베어링
    # 전자·디스플레이·부품
    "009150": "전자·디스플레이·부품", # 삼성전기
    "011070": "전자·디스플레이·부품", # LG이노텍
    "066570": "전자·디스플레이·부품", # LG전자
    "034220": "전자·디스플레이·부품", # LG디스플레이
    # 자동차
    "005380": "자동차·모빌리티", # 현대차
    "000270": "자동차·모빌리티", # 기아
    "012330": "자동차·모빌리티", # 현대모비스
    "011210": "자동차·모빌리티", # 현대위아
    # 방산·우주
    "012450": "방산·우주항공",   # 한화에어로스페이스
    "064350": "방산·우주항공",   # 현대로템
    "079550": "방산·우주항공",   # LIG넥스원
    "047810": "방산·우주항공",   # 한국항공우주
    "272210": "방산·우주항공",   # 한화시스템
    "103140": "방산·우주항공",   # 풍산
    # 조선·해운·운송
    "329180": "조선·해운·운송",  # HD현대중공업
    "009540": "조선·해운·운송",  # HD한국조선해양
    "010620": "조선·해운·운송",  # HD현대미포
    "042660": "조선·해운·운송",  # 한화오션
    "010140": "조선·해운·운송",  # 삼성중공업
    "443060": "조선·해운·운송",  # HD현대마린솔루션
    "011200": "조선·해운·운송",  # HMM
    "086280": "조선·해운·운송",  # 현대글로비스
    "003490": "조선·해운·운송",  # 대한항공
    # 전력·원전
    "267260": "전력·원자력·에너지", # HD현대일렉트릭
    "298040": "전력·원자력·에너지", # 효성중공업
    "010120": "전력·원자력·에너지", # LS ELECTRIC
    "034020": "전력·원자력·에너지", # 두산에너빌리티
    "015760": "전력·원자력·에너지", # 한국전력
    "052690": "전력·원자력·에너지", # 한전기술
    "051600": "전력·원자력·에너지", # 한전KPS
    "001440": "전력·원자력·에너지", # 대한전선
    "229640": "전력·원자력·에너지", # LS에코에너지
    # 로봇
    "277810": "로봇·자동화",     # 레인보우로보틱스
    "454910": "로봇·자동화",     # 두산로보틱스
    "108490": "로봇·자동화",     # 로보티즈
    "090710": "로봇·자동화",     # 휴림로봇
    "056080": "로봇·자동화",     # 유진로봇
    "348340": "로봇·자동화",     # 뉴로메카
    "090460": "로봇·자동화",     # 비에이치
    # IT·AI·SW
    "035420": "IT·AI·소프트웨어", # NAVER
    "035720": "IT·AI·소프트웨어", # 카카오
    "018260": "IT·AI·소프트웨어", # 삼성에스디에스
    "307950": "IT·AI·소프트웨어", # 현대오토에버
    "064400": "IT·AI·소프트웨어", # LG씨엔에스
    "079940": "IT·AI·소프트웨어", # 가비아
    "017670": "IT·AI·소프트웨어", # SK텔레콤
    "030200": "IT·AI·소프트웨어", # KT
    "032640": "IT·AI·소프트웨어", # LG유플러스
    # 건설·기계·산업재
    "028050": "건설·기계·산업재", # 삼성E&A
    "000720": "건설·기계·산업재", # 현대건설
    "047040": "건설·기계·산업재", # 대우건설
    "002380": "건설·기계·산업재", # KCC
    "047050": "건설·기계·산업재", # 포스코인터내셔널
    # 소비재
    "021240": "화장품·패션·소비재", # 코웨이
    # 바이오
    "140410": "바이오·헬스케어",  # 메지온
    # 화학·철강
    "051910": "화학·철강·소재",  # LG화학
    "005490": "화학·철강·소재",  # POSCO홀딩스
    "010130": "화학·철강·소재",  # 고려아연
    "004020": "화학·철강·소재",  # 현대제철
    # 금융·지주
    "402340": "금융·지주·리츠",  # SK스퀘어
    "000810": "금융·지주·리츠",  # 삼성화재
    "032830": "금융·지주·리츠",  # 삼성생명
    "028260": "금융·지주·리츠",  # 삼성물산
    "003550": "금융·지주·리츠",  # LG
    "034730": "금융·지주·리츠",  # SK
    "000880": "금융·지주·리츠",  # 한화
    "267250": "금융·지주·리츠",  # HD현대
    "006260": "금융·지주·리츠",  # LS
    "000150": "금융·지주·리츠",  # 두산
}

NAVER_IND_MAP = {
    "제약": "바이오·헬스케어",
    "생물공학": "바이오·헬스케어",
    "생명과학도구및서비스": "바이오·헬스케어",
    "건강관리장비와용품": "바이오·헬스케어",
    "건강관리기술": "바이오·헬스케어",
    "건강관리업체및서비스": "바이오·헬스케어",
    "반도체와반도체장비": "반도체 소부장",
    "소프트웨어": "IT·AI·소프트웨어",
    "IT서비스": "IT·AI·소프트웨어",
    "양방향미디어와서비스": "IT·AI·소프트웨어",
    "인터넷과카탈로그소매": "IT·AI·소프트웨어",
    "무선통신서비스": "IT·AI·소프트웨어",
    "다각화된통신서비스": "IT·AI·소프트웨어",
    "컴퓨터와주변기기": "IT·AI·소프트웨어",
    "디스플레이장비및부품": "전자·디스플레이·부품",
    "디스플레이패널": "전자·디스플레이·부품",
    "전자장비와기기": "전자·디스플레이·부품",
    "전자제품": "전자·디스플레이·부품",
    "핸드셋": "전자·디스플레이·부품",
    "통신장비": "전자·디스플레이·부품",
    "가정용기기와용품": "전자·디스플레이·부품",
    "사무용전자제품": "전자·디스플레이·부품",
    "전기제품": "전자·디스플레이·부품",
    "자동차": "자동차·모빌리티",
    "자동차부품": "자동차·모빌리티",
    "우주항공과국방": "방산·우주항공",
    "조선": "조선·해운·운송",
    "해운사": "조선·해운·운송",
    "항공사": "조선·해운·운송",
    "항공화물운송과물류": "조선·해운·운송",
    "도로와철도운송": "조선·해운·운송",
    "운송인프라": "조선·해운·운송",
    "전기장비": "전력·원자력·에너지",
    "전기유틸리티": "전력·원자력·에너지",
    "가스유틸리티": "전력·원자력·에너지",
    "복합유틸리티": "전력·원자력·에너지",
    "석유와가스": "전력·원자력·에너지",
    "에너지장비및서비스": "친환경·신재생",
    "화학": "화학·철강·소재",
    "철강": "화학·철강·소재",
    "비철금속": "화학·철강·소재",
    "종이와목재": "화학·철강·소재",
    "포장재": "화학·철강·소재",
    "건설": "건설·기계·산업재",
    "건축자재": "건설·기계·산업재",
    "건축제품": "건설·기계·산업재",
    "기계": "건설·기계·산업재",
    "무역회사와판매업체": "건설·기계·산업재",
    "상업서비스와공급품": "건설·기계·산업재",
    "은행": "금융·지주·리츠",
    "증권": "금융·지주·리츠",
    "손해보험": "금융·지주·리츠",
    "생명보험": "금융·지주·리츠",
    "카드": "금융·지주·리츠",
    "창업투자": "금융·지주·리츠",
    "기타금융": "금융·지주·리츠",
    "복합기업": "금융·지주·리츠",
    "부동산": "금융·지주·리츠",
    "화장품": "화장품·패션·소비재",
    "섬유,의류,신발,호화품": "화장품·패션·소비재",
    "백화점과일반상점": "화장품·패션·소비재",
    "판매업체": "화장품·패션·소비재",
    "전문소매": "화장품·패션·소비재",
    "가정용품": "화장품·패션·소비재",
    "가구": "화장품·패션·소비재",
    "교육서비스": "화장품·패션·소비재",
    "문구류": "화장품·패션·소비재",
    "다각화된소비자서비스": "화장품·패션·소비재",
    "식품": "음식료·농수산",
    "음료": "음식료·농수산",
    "담배": "음식료·농수산",
    "식품과기본식료품소매": "음식료·농수산",
    "게임엔터테인먼트": "엔터·게임·미디어·레저",
    "방송과엔터테인먼트": "엔터·게임·미디어·레저",
    "광고": "엔터·게임·미디어·레저",
    "출판": "엔터·게임·미디어·레저",
    "호텔,레스토랑,레저": "엔터·게임·미디어·레저",
    "레저용장비와제품": "엔터·게임·미디어·레저",
}

BATTERY_THEMES = {
    "2차전지", "2차전지(생산)", "2차전지(소재/부품)", "2차전지(장비)",
    "2차전지(전고체)", "2차전지(LFP)", "2차전지(나트륨이온)", "폐배터리", "리튬"
}
ROBOT_THEMES = {"로봇(산업용/협동)", "휴머노이드/피지컬AI"}
SECURITY_THEMES = {"정보보안", "물리보안"}
SEMI_CORE_THEMES = {"반도체 대표주", "시스템반도체", "전력반도체", "뉴로모픽 반도체", "AI반도체"}
SEMI_EQ_THEMES = {"반도체 장비", "반도체 재료/부품", "반도체 기판"}


def classify(s):
    code = s["code"]
    name = s["name"]
    n_ind = s.get("naver_industry", "")
    k_ind = s.get("kind_industry", "")
    prod = s.get("products", "")
    themes = set(s.get("themes", []))
    text = f"{name} {k_ind} {prod}"

    # 0. SPACs (strictly by name so SPAC-merged operating companies aren't misclassified)
    if "스팩" in name or "기업인수목적" in name:
        return "스팩(SPAC)"

    # 1. Explicit flagship overrides
    if code in EXPLICIT_SECTOR:
        return EXPLICIT_SECTOR[code]

    # 2. Dedicated 2차전지 sector
    exclude_for_battery = {
        "제약", "생물공학", "은행", "증권", "손해보험", "생명보험", "식품", "음료",
        "게임엔터테인먼트", "방송과엔터테인먼트", "화장품", "건설", "항공사", "해운사", "조선", "무역회사와판매업체"
    }
    if n_ind not in exclude_for_battery:
        if (
            {"2차전지(생산)", "2차전지(소재/부품)", "2차전지(장비)", "폐배터리", "2차전지(전고체)", "2차전지(LFP)", "2차전지(나트륨이온)"} & themes
            or ("2차전지" in themes and n_ind in {"전기제품", "화학", "기계", "전자장비와기기", "디스플레이장비및부품", "비철금속", "자동차부품", "반도체와반도체장비", ""})
            or any(k in prod for k in ["2차전지", "이차전지", "양극재", "음극재", "전해액", "전해질", "분리막", "리튬이온전지", "리튬배터리", "폐배터리", "전지박", "동박"])
        ):
            if n_ind == "반도체와반도체장비" and not any(k in prod for k in ["2차전지", "이차전지", "배터리", "양극", "음극", "전해", "분리막"]):
                pass
            else:
                return "2차전지"

    # 3. Dedicated 친환경·신재생 sector
    exclude_for_eco = {
        "제약", "생물공학", "은행", "증권", "손해보험", "생명보험", "게임엔터테인먼트",
        "방송과엔터테인먼트", "화장품", "반도체와반도체장비", "건설", "건축자재", "가정용기기와용품"
    }
    if n_ind not in exclude_for_eco:
        if (
            n_ind == "에너지장비및서비스"
            or (themes & {"태양광에너지", "풍력에너지", "폐기물처리", "탈플라스틱/친환경", "연료전지(SOFC)", "탄소배출권/CCUS"})
            or ("수소에너지" in themes and n_ind in {"기계", "전기장비", "전기제품", "화학", "에너지장비및서비스", "상업서비스와공급품", ""})
            or ("수자원" in themes and n_ind in {"상업서비스와공급품", "기계", "화학", ""})
            or any(k in text for k in ["폐기물", "태양광", "풍력발전", "풍력타워", "연료전지", "수처리", "환경오염방지", "친환경", "탄소배출", "바이오디젤", "신재생에너지", "자원순환"])
        ):
            if n_ind in {"자동차", "자동차부품", "조선", "철강"} and not any(k in prod for k in ["태양광", "풍력", "폐기물", "수처리", "연료전지", "친환경", "바이오디젤"]):
                pass
            else:
                return "친환경·신재생"

    # 4. 보안
    if (
        (themes & SECURITY_THEMES and n_ind in {"소프트웨어", "IT서비스", "전자장비와기기", "통신장비", "상업서비스와공급품", "컴퓨터와주변기기", "반도체와반도체장비", ""})
        or any(k in text for k in ["정보보안", "사이버보안", "보안솔루션", "네트워크보안", "보안시스템", "물리보안", "출입통제", "CCTV", "암호화", "방화벽", "백신소프트웨어"])
    ):
        if n_ind not in {"제약", "생물공학", "식품", "건설"}:
            return "보안"

    # 5. 로봇·자동화
    if (
        (themes & ROBOT_THEMES and n_ind in {"기계", "전자장비와기기", "전기장비", "소프트웨어", "자동차부품", "전기제품", ""})
        or any(k in prod for k in ["산업용 로봇", "협동로봇", "서비스로봇", "로봇", "스마트팩토리", "공장자동화", "물류자동화", "감속기"])
    ):
        if n_ind not in {"제약", "생물공학", "반도체와반도체장비", "디스플레이장비및부품", "우주항공과국방", "조선", "IT서비스"}:
            return "로봇·자동화"

    # 6. 반도체 vs 반도체 소부장
    if n_ind == "반도체와반도체장비":
        if (
            (themes & SEMI_CORE_THEMES and not (themes & SEMI_EQ_THEMES))
            or any(k in prod for k in ["팹리스", "시스템반도체", "비메모리", "메모리반도체", "반도체 설계", "반도체 칩", "구동칩", "DDI", "PMIC", "MCU", "SoC", "이미지센서", "전력반도체", "AI반도체"])
        ):
            return "반도체"
        return "반도체 소부장"

    if (themes & SEMI_EQ_THEMES) and n_ind in {"화학", "전자장비와기기", "기계", "디스플레이장비및부품", "전기제품"}:
        if any(k in prod for k in ["반도체", "웨이퍼", "포토레지스트", "식각", "증착", "패키징", "리드프레임", "테스트소켓", "프로브카드"]):
            return "반도체 소부장"

    # 7. 방산·우주항공
    if n_ind == "우주항공과국방" or any(k in prod for k in ["방산", "방위산업", "무기체계", "유도무기", "군수", "인공위성", "우주발사체", "전술통신", "항공기 부품"]):
        return "방산·우주항공"

    # 8. 조선·해운·운송
    if "조선기자재" in themes and n_ind in {"기계", "철강", "전기장비", "화학", "건축자재"} and any(k in prod for k in ["선박", "조선", "해양플랜트", "엔진", "보냉재", "피팅", "밸브"]):
        return "조선·해운·운송"

    # 9. 전력·원자력·에너지
    if (themes & {"전력설비", "전선", "원자력발전"}) and n_ind in {"전기장비", "전기제품", "기계", "전자장비와기기"}:
        if any(k in prod for k in ["변압기", "차단기", "개폐기", "배전반", "전선", "케이블", "원자력", "원전", "발전설비", "전력기기", "송전"]):
            return "전력·원자력·에너지"

    # 10. Naver WICS industry mapping
    if n_ind in NAVER_IND_MAP:
        return NAVER_IND_MAP[n_ind]

    # 11. Fallback using KIND industry & products
    if any(k in text for k in ["리츠", "부동산투자회사", "부동산 임대", "부동산 개발", "신탁", "지주", "홀딩스", "금융", "은행", "증권", "보험", "투자", "캐피탈"]):
        return "금융·지주·리츠"
    if any(k in text for k in ["의약품", "바이오", "제약", "의료기기", "진단", "백신", "치료제", "신약", "헬스케어", "병원"]):
        return "바이오·헬스케어"
    if any(k in text for k in ["반도체", "웨이퍼"]):
        return "반도체 소부장"
    if any(k in text for k in ["소프트웨어", "플랫폼", "클라우드", "인공지능", "AI", "정보통신", "IT", "데이터", "인터넷", "모바일"]):
        return "IT·AI·소프트웨어"
    if any(k in text for k in ["게임", "엔터", "방송", "영화", "드라마", "웹툰", "광고", "출판", "호텔", "여행", "카지노", "레저"]):
        return "엔터·게임·미디어·레저"
    if any(k in text for k in ["화장품", "의류", "섬유", "패션", "유통", "백화점", "소매", "가구", "교육"]):
        return "화장품·패션·소비재"
    if any(k in text for k in ["식품", "음료", "주류", "사료", "농업", "수산", "축산", "제과", "라면"]):
        return "음식료·농수산"
    if any(k in text for k in ["자동차", "차량", "타이어", "모빌리티"]):
        return "자동차·모빌리티"
    if any(k in text for k in ["조선", "선박", "해운", "항공", "물류", "운송"]):
        return "조선·해운·운송"
    if any(k in text for k in ["화학", "철강", "금속", "제지", "포장", "플라스틱", "고무"]):
        return "화학·철강·소재"
    if any(k in text for k in ["건설", "토목", "시멘트", "건축", "기계", "설비", "도매", "무역"]):
        return "건설·기계·산업재"
    if any(k in text for k in ["전자", "디스플레이", "OLED", "LCD", "PCB", "통신장비", "전기"]):
        return "전자·디스플레이·부품"
    if any(k in text for k in ["전력", "가스", "석유", "에너지", "발전"]):
        return "전력·원자력·에너지"

    return "건설·기계·산업재"


def build_html(stocks):
    # Compact payload to keep HTML fast & lightweight
    # Fields: [code, name, market(0=KOSPI,1=KOSDAQ), sectorIdx, marketCap, price, changeRate, subInd, products, themes, tradingValue(백만원)]
    sector_names = [m[0] for m in SECTOR_META]
    sec_to_idx = {name: i for i, name in enumerate(sector_names)}

    prices_file = BASE_DIR / "prices.json"
    initial_trend = {}
    initial_prices = {}
    if prices_file.exists():
        try:
            with open(prices_file, encoding="utf-8") as pf:
                pdata = json.load(pf)
                initial_trend = pdata.get("market_trend", {})
                initial_prices = pdata.get("prices", {})
        except Exception:
            initial_trend = {}
            initial_prices = {}

    compact_stocks = []
    for s in sorted(stocks, key=lambda x: (-x["market_cap"], x["name"])):
        p_info = initial_prices.get(s["code"])
        mc = p_info[0] if p_info and len(p_info) > 0 else s["market_cap"]
        pr = p_info[1] if p_info and len(p_info) > 1 else s["price"]
        cr = p_info[2] if p_info and len(p_info) > 2 else s["change_rate"]
        tv = p_info[3] if p_info and len(p_info) > 3 else s.get("trading_value", 0)
        compact_stocks.append([
            s["code"],
            s["name"],
            0 if s["market"] == "KOSPI" else 1,
            sec_to_idx[s["sector"]],
            mc,
            pr,
            cr,
            s.get("naver_industry") or s.get("kind_industry") or "",
            (s.get("products") or "")[:90],
            s.get("themes", []),
            tv,
        ])

    sector_meta_json = json.dumps(
        [{"name": m[0], "desc": m[1], "color": m[2], "special": m[3]} for m in SECTOR_META],
        ensure_ascii=False,
    )
    stocks_json = json.dumps(compact_stocks, ensure_ascii=False, separators=(",", ":"))
    trend_json = json.dumps(initial_trend, ensure_ascii=False, separators=(",", ":"))
    generated_at = datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")

    html_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>한국 코스피·코스닥 전 종목 주요 섹터 분류표</title>
<style>
  :root {{
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1e293b;
    --border: #273449;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --kospi: #3b82f6;
    --kosdaq: #10b981;
    --up: #ef4444;
    --down: #3b82f6;
    --special-bg: rgba(16, 185, 129, 0.14);
    --special-border: rgba(16, 185, 129, 0.55);
  }}
  body.light {{
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --border: #e2e8f0;
    --text: #0f172a;
    --muted: #64748b;
    --accent: #0284c7;
    --special-bg: rgba(16, 185, 129, 0.08);
    --special-border: rgba(16, 185, 129, 0.45);
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, 'Malgun Gothic', 'Segoe UI', sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }}
  .container {{
    max-width: 1480px;
    margin: 0 auto;
    padding: 24px 20px 64px;
  }}
  header {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 16px;
    margin-bottom: 20px;
    padding-bottom: 18px;
    border-bottom: 1px solid var(--border);
  }}
  .title-wrap h1 {{
    margin: 0 0 6px;
    font-size: 1.65rem;
    font-weight: 800;
    letter-spacing: -0.02em;
  }}
  .title-wrap p {{
    margin: 0;
    color: var(--muted);
    font-size: 0.9rem;
  }}
  .header-actions {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }}
  .btn {{
    background: var(--surface-2);
    color: var(--text);
    border: 1px solid var(--border);
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s;
  }}
  .btn:hover {{ border-color: var(--accent); color: var(--accent); }}
  .btn.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}

  /* Market Supply/Demand Trend bar */
  .trend-row {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
    gap: 12px;
    margin-bottom: 14px;
  }}
  .trend-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 13px 16px;
  }}
  .trend-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    margin-bottom: 10px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border);
  }}
  .trend-title {{
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 800;
    font-size: 0.96rem;
  }}
  .trend-idx {{
    font-size: 0.92rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
  }}
  .trend-unit {{
    font-size: 0.72rem;
    color: var(--muted);
    font-weight: 500;
  }}
  .trend-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }}
  .trend-cell {{
    background: var(--surface-2);
    border-radius: 8px;
    padding: 8px 6px;
    text-align: center;
  }}
  .trend-cell-label {{
    font-size: 0.74rem;
    color: var(--muted);
    font-weight: 600;
    margin-bottom: 3px;
  }}
  .trend-cell-val {{
    font-size: 0.9rem;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
  }}

  /* Leading Sectors & Themes TOP 2 row */
  .leaders-row {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 20px;
  }}
  @media (max-width: 1150px) {{
    .leaders-row {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  }}
  @media (max-width: 640px) {{
    .leaders-row {{ grid-template-columns: 1fr; }}
  }}
  .leader-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 13px 15px;
    cursor: pointer;
    transition: transform 0.12s, border-color 0.15s, box-shadow 0.15s;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}
  .leader-card:hover {{
    transform: translateY(-2px);
    border-color: var(--accent);
  }}
  .leader-card.active {{
    border-color: var(--accent);
    box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25);
  }}
  .leader-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }}
  .leader-kind {{
    font-size: 0.74rem;
    font-weight: 700;
    color: var(--muted);
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }}
  .rank-pill {{
    display: inline-block;
    font-size: 0.68rem;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 5px;
    background: rgba(239, 68, 68, 0.16);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.35);
  }}
  .rank-pill.r2 {{
    background: rgba(56, 189, 248, 0.15);
    color: var(--accent);
    border-color: rgba(56, 189, 248, 0.35);
  }}
  body.light .rank-pill {{ color: #dc2626; }}
  .score-badge {{
    font-size: 0.78rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 99px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--text);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }}
  .leader-name {{
    font-size: 1.12rem;
    font-weight: 800;
    display: flex;
    align-items: center;
    gap: 7px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .leader-metrics {{
    font-size: 0.77rem;
    color: var(--muted);
    display: flex;
    flex-wrap: wrap;
    gap: 4px 8px;
    font-variant-numeric: tabular-nums;
  }}
  .leader-stock {{
    font-size: 0.78rem;
    color: var(--muted);
    padding-top: 5px;
    border-top: 1px dashed var(--border);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .leader-stock strong {{ color: var(--text); font-weight: 700; }}

  /* Controls */
  .controls {{
    position: sticky;
    top: 0;
    z-index: 30;
    background: var(--bg);
    padding: 12px 0;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    border-bottom: 1px solid var(--border);
    margin-bottom: 18px;
  }}
  .search-box {{
    flex: 1 1 280px;
    position: relative;
  }}
  .search-box input {{
    width: 100%;
    padding: 10px 36px 10px 14px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-size: 0.92rem;
    outline: none;
  }}
  .search-box input:focus {{ border-color: var(--accent); }}
  .clear-btn {{
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
    background: none;
    border: none;
    color: var(--muted);
    cursor: pointer;
    font-size: 1rem;
    display: none;
  }}
  .pill-group {{
    display: flex;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 3px;
    gap: 2px;
  }}
  .pill {{
    border: none;
    background: transparent;
    color: var(--muted);
    padding: 6px 12px;
    border-radius: 7px;
    font-size: 0.83rem;
    font-weight: 600;
    cursor: pointer;
  }}
  .pill.active {{ background: var(--surface-2); color: var(--text); }}
  select.ctrl-select {{
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 9px 12px;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
  }}
  label.chk-wrap {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.84rem;
    color: var(--muted);
    cursor: pointer;
    user-select: none;
    padding: 0 6px;
  }}

  /* Sector Grid */
  .sector-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(232px, 1fr));
    gap: 10px;
    margin-bottom: 24px;
  }}
  .sec-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px 14px;
    cursor: pointer;
    transition: transform 0.12s, border-color 0.12s, box-shadow 0.12s;
    position: relative;
    overflow: hidden;
  }}
  .sec-card:hover {{ transform: translateY(-2px); border-color: var(--accent); }}
  .sec-card.active {{
    border-color: var(--accent);
    box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25);
  }}
  .sec-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    margin-bottom: 4px;
  }}
  .sec-name {{
    font-weight: 700;
    font-size: 0.93rem;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 5px;
    min-width: 0;
  }}
  .updown-mini {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 0.71rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    white-space: nowrap;
  }}
  .section-updown {{
    font-size: 0.78rem;
    gap: 5px;
    padding: 2px 7px;
    border-radius: 6px;
    background: var(--surface);
    border: 1px solid var(--border);
  }}
  .up-cnt {{ color: var(--up); }}
  .dn-cnt {{ color: var(--down); }}
  .sec-dot {{
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
  }}
  .special-tag {{
    font-size: 0.68rem;
    padding: 1px 6px;
    border-radius: 99px;
    background: rgba(16, 185, 129, 0.2);
    color: #34d399;
    font-weight: 700;
    border: 1px solid rgba(16, 185, 129, 0.4);
  }}
  body.light .special-tag {{ color: #059669; }}
  .sec-count {{ font-size: 0.9rem; font-weight: 800; color: var(--text); }}
  .sec-meta {{ font-size: 0.75rem; color: var(--muted); display: flex; justify-content: space-between; }}
  .sec-bar-bg {{
    height: 4px;
    background: var(--surface-2);
    border-radius: 99px;
    margin-top: 8px;
    overflow: hidden;
  }}
  .sec-bar {{ height: 100%; border-radius: 99px; }}

  /* Sector Sections */
  .section-block {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    margin-bottom: 18px;
    overflow: hidden;
  }}
  .section-head {{
    padding: 14px 18px;
    background: var(--surface-2);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    border-bottom: 1px solid var(--border);
  }}
  .section-head-left {{
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }}
  .section-title {{ font-size: 1.08rem; font-weight: 800; }}
  .section-desc {{ font-size: 0.82rem; color: var(--muted); }}
  .section-badge {{
    font-size: 0.78rem;
    padding: 3px 9px;
    border-radius: 99px;
    background: var(--surface);
    border: 1px solid var(--border);
    font-weight: 700;
  }}

  /* Stock Table */
  .table-wrap {{ overflow-x: auto; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.86rem;
  }}
  th {{
    text-align: left;
    padding: 10px 14px;
    font-size: 0.77rem;
    color: var(--muted);
    font-weight: 700;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }}
  th.th-sort {{
    cursor: pointer;
    user-select: none;
    transition: color 0.15s;
  }}
  th.th-sort:hover {{ color: var(--accent); }}
  th.th-sort.active {{ color: var(--accent); }}
  .sort-ico {{ font-size: 0.72rem; margin-left: 3px; opacity: 0.7; }}
  th.th-sort.active .sort-ico {{ opacity: 1; }}
  td {{
    padding: 9px 14px;
    border-bottom: 1px solid var(--border);
    vertical-align: middle;
  }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: rgba(148, 163, 184, 0.06); }}
  tr.row-highlight td {{ background: rgba(56, 189, 248, 0.12); }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
  .stock-link {{
    color: var(--text);
    text-decoration: none;
    font-weight: 700;
  }}
  .stock-link:hover {{ color: var(--accent); text-decoration: underline; }}
  .code-txt {{ font-size: 0.76rem; color: var(--muted); font-family: monospace; margin-left: 5px; }}
  .mkt-badge {{
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 5px;
    color: #fff;
  }}
  .mkt-kospi {{ background: var(--kospi); }}
  .mkt-kosdaq {{ background: var(--kosdaq); }}
  .rate-up {{ color: var(--up); font-weight: 700; }}
  .rate-down {{ color: var(--down); font-weight: 700; }}
  .rate-flat {{ color: var(--muted); }}
  .sub-ind {{ font-size: 0.8rem; color: var(--muted); white-space: nowrap; }}
  .prod-txt {{
    font-size: 0.8rem;
    color: var(--muted);
    max-width: 340px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}
  .theme-wrap {{ display: flex; flex-wrap: wrap; gap: 4px; max-width: 260px; }}
  .theme-chip {{
    font-size: 0.7rem;
    padding: 2px 6px;
    border-radius: 5px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--muted);
    cursor: pointer;
    white-space: nowrap;
  }}
  .theme-chip:hover {{ border-color: var(--accent); color: var(--accent); }}
  .theme-chip.active {{
    border-color: var(--accent);
    color: var(--accent);
    background: rgba(56, 189, 248, 0.14);
    font-weight: 700;
  }}
  .theme-more {{
    font-size: 0.68rem;
    color: var(--muted);
    padding: 2px 4px;
    white-space: nowrap;
  }}
  .sec-mini-chip {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 6px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--text);
    cursor: pointer;
    white-space: nowrap;
  }}
  .sec-mini-chip:hover {{ border-color: var(--accent); color: var(--accent); }}
  .more-bar {{
    padding: 10px 18px;
    text-align: center;
    background: var(--surface);
    border-top: 1px solid var(--border);
  }}
  .empty-state {{
    text-align: center;
    padding: 60px 20px;
    color: var(--muted);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
  }}
  footer {{
    margin-top: 32px;
    text-align: center;
    color: var(--muted);
    font-size: 0.8rem;
  }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div class="title-wrap">
      <h1>한국 코스피·코스닥 전 종목 주요 섹터 분류표</h1>
      <p>KRX 상장법인 전체(코스피 + 코스닥) · <strong>2차전지</strong> 및 <strong>친환경·신재생</strong> 별도 섹터 분리 · 시세 기준: <strong id="updatedAt">{generated_at}</strong> (실시간 새로고침 지원)</p>
    </div>
    <div class="header-actions">
      <button class="btn active" id="btnRefresh">시세 새로고침</button>
      <button class="btn" id="btnTheme">라이트 모드</button>
      <button class="btn" id="btnCsv">CSV 내보내기</button>
    </div>
  </header>

  <div class="trend-row" id="trendRow"></div>
  <div class="leaders-row" id="leadersRow"></div>

  <div class="controls">
    <div class="search-box">
      <input type="text" id="searchInput" placeholder="종목명, 종목코드, 주요제품, 업종, 테마 검색 (예: 삼성전자, HBM, 2차전지, 태양광)..." />
      <button class="clear-btn" id="clearSearch">✕</button>
    </div>
    <div class="pill-group" id="marketFilter">
      <button class="pill active" data-mkt="all">전체</button>
      <button class="pill" data-mkt="0">코스피</button>
      <button class="pill" data-mkt="1">코스닥</button>
    </div>
    <select class="ctrl-select" id="sortSelect">
      <option value="cap">시가총액순</option>
      <option value="tv">거래대금순</option>
      <option value="rate">등락률순</option>
      <option value="name">종목명순</option>
    </select>
    <label class="chk-wrap">
      <input type="checkbox" id="hideSpac" />
      스팩(SPAC) 제외
    </label>
    <button class="btn" id="btnResetSector" style="display:none;">전체 섹터 보기</button>
  </div>

  <div class="sector-grid" id="sectorGrid"></div>
  <div id="contentArea"></div>

  <footer>
    데이터 출처: 한국거래소 KIND 상장법인목록 · 네이버 증권 업종/테마/시세 API · 종목명 클릭 시 네이버 증권 상세 페이지로 이동합니다.
  </footer>
</div>

<script>
const SECTORS = {sector_meta_json};
// [code, name, market(0=KOSPI,1=KOSDAQ), sectorIdx, marketCap(억원), price, changeRate, subInd, products, themes, tradingValue(백만원)]
const STOCKS = {stocks_json};
let MARKET_TREND = {trend_json};
let CURRENT_UPDATED_AT = "{generated_at}";
const LIVE_API_BASE = "https://krx-live-proxy.hyunko6332.workers.dev";

const state = {{
  search: '',
  market: 'all',
  sort: 'cap',
  headerSort: null, // null | 'cap' | 'rate' | 'tv'
  hideSpac: false,
  selectedSector: null, // null = all
  selectedTheme: null,  // string theme name when viewing unified theme table
  highlightCode: null,  // stock code highlighted when jumping from search -> theme
  expandedSectors: new Set()
}};
let CURRENT_TOP_THEMES = [];

const SPAC_IDX = SECTORS.findIndex(s => s.name === '스팩(SPAC)');
const BATTERY_IDX = SECTORS.findIndex(s => s.name === '2차전지');
const ECO_IDX = SECTORS.findIndex(s => s.name === '친환경·신재생');

function fmtCap(eok) {{
  if (!eok || eok <= 0) return '-';
  if (eok >= 10000) {{
    const jo = Math.floor(eok / 10000);
    const rem = eok % 10000;
    return rem > 0 ? `${{jo.toLocaleString()}}조 ${{rem.toLocaleString()}}억` : `${{jo.toLocaleString()}}조`;
  }}
  return `${{eok.toLocaleString()}}억`;
}}

function fmtTradingVal(mil) {{
  if (!mil || mil <= 0) return '-';
  if (mil >= 1000000) {{
    const jo = Math.floor(mil / 1000000);
    const eok = Math.round((mil % 1000000) / 100);
    return eok > 0 ? `${{jo.toLocaleString()}}조 ${{eok.toLocaleString()}}억` : `${{jo.toLocaleString()}}조`;
  }}
  if (mil >= 1000) {{
    return `${{Math.round(mil / 100).toLocaleString()}}억`;
  }}
  if (mil >= 100) {{
    return `${{(mil / 100).toFixed(1)}}억`;
  }}
  return `${{mil.toLocaleString()}}백만`;
}}

function fmtRate(r) {{
  if (r === '' || r === null || r === undefined) return '<span class="rate-flat">-</span>';
  const v = parseFloat(r);
  if (isNaN(v)) return '<span class="rate-flat">-</span>';
  if (v > 0) return `<span class="rate-up">+${{v.toFixed(2)}}%</span>`;
  if (v < 0) return `<span class="rate-down">${{v.toFixed(2)}}%</span>`;
  return `<span class="rate-flat">0.00%</span>`;
}}

function esc(str) {{
  return String(str || '').replace(/[&<>"']/g, m => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[m]));
}}

function getFilteredStocks(ignoreGroup = false) {{
  const q = state.search.trim().toLowerCase();
  return STOCKS.filter(s => {{
    if (state.hideSpac && s[3] === SPAC_IDX) return false;
    if (state.market !== 'all' && String(s[2]) !== state.market) return false;
    if (!ignoreGroup) {{
      if (state.selectedTheme !== null) {{
        if (!(s[9] || []).includes(state.selectedTheme)) return false;
      }} else if (state.selectedSector !== null && s[3] !== state.selectedSector) {{
        return false;
      }}
    }}
    if (q) {{
      const hay = (s[0] + ' ' + s[1] + ' ' + s[7] + ' ' + s[8] + ' ' + s[9].join(' ') + ' ' + SECTORS[s[3]].name).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
}}

function sortList(arr) {{
  const copy = arr.slice();
  const activeSort = state.headerSort || state.sort;
  if (activeSort === 'cap') copy.sort((a, b) => (b[4] - a[4]) || a[1].localeCompare(b[1], 'ko'));
  else if (activeSort === 'tv') copy.sort((a, b) => ((b[10] || 0) - (a[10] || 0)) || (b[4] - a[4]));
  else if (activeSort === 'name') copy.sort((a, b) => a[1].localeCompare(b[1], 'ko'));
  else if (activeSort === 'rate') copy.sort((a, b) => (parseFloat(b[6] || -999) - parseFloat(a[6] || -999)) || (b[4] - a[4]));
  return copy;
}}

function fmtNetBuy(eok) {{
  if (eok === null || eok === undefined || isNaN(eok)) return '<span class="rate-flat">-</span>';
  const n = Number(eok);
  const absStr = Math.abs(n).toLocaleString() + '억';
  if (n > 0) return `<span class="rate-up">+${{absStr}}</span>`;
  if (n < 0) return `<span class="rate-down">-${{absStr}}</span>`;
  return `<span class="rate-flat">0억</span>`;
}}

function renderMarketTrend() {{
  const el = document.getElementById('trendRow');
  const markets = [
    {{ key: 'KOSPI', label: '코스피 수급현황', badge: 'KOSPI', cls: 'mkt-kospi' }},
    {{ key: 'KOSDAQ', label: '코스닥 수급현황', badge: 'KOSDAQ', cls: 'mkt-kosdaq' }},
  ];
  el.innerHTML = markets.map(m => {{
    const d = (MARKET_TREND && MARKET_TREND[m.key]) || {{}};
    const priceHtml = d.price
      ? `<span class="trend-idx">${{esc(d.price)}} ${{fmtRate(d.rate)}}</span>`
      : '';
    return `
      <div class="trend-card">
        <div class="trend-head">
          <div class="trend-title">
            <span class="mkt-badge ${{m.cls}}">${{m.badge}}</span>
            <span>${{m.label}}</span>
            ${{priceHtml}}
          </div>
          <span class="trend-unit">당일 순매수(억)</span>
        </div>
        <div class="trend-grid">
          <div class="trend-cell">
            <div class="trend-cell-label">개인</div>
            <div class="trend-cell-val">${{fmtNetBuy(d.personal)}}</div>
          </div>
          <div class="trend-cell">
            <div class="trend-cell-label">외국인</div>
            <div class="trend-cell-val">${{fmtNetBuy(d.foreign)}}</div>
          </div>
          <div class="trend-cell">
            <div class="trend-cell-label">기관</div>
            <div class="trend-cell-val">${{fmtNetBuy(d.institutional)}}</div>
          </div>
          <div class="trend-cell">
            <div class="trend-cell-label">기타법인</div>
            <div class="trend-cell-val">${{fmtNetBuy(d.etc_corp)}}</div>
          </div>
        </div>
      </div>
    `;
  }}).join('');
}}

function scoreLeaderGroups(groupMap, minCount) {{
  // Universe trading value 90th percentile for time-adaptive liquidity weighting
  const activeTvs = [];
  for (const s of STOCKS) {{
    if (s[3] === SPAC_IDX) continue;
    if (state.market !== 'all' && String(s[2]) !== state.market) continue;
    if ((s[10] || 0) > 0) activeTvs.push(s[10]);
  }}
  activeTvs.sort((a, b) => a - b);
  const p90 = activeTvs.length ? activeTvs[Math.floor(activeTvs.length * 0.9)] : 2000;
  const leaderRef = Math.max(2000, p90);
  const logRef = Math.log10(1 + leaderRef);

  const stats = [];
  for (const [key, entry] of groupMap.entries()) {{
    const arr = entry.items;
    const n = arr.length;
    if (n < minCount) continue;

    let upCount = 0, up5 = 0, up10 = 0, up20 = 0;
    let rateSum = 0, wSum = 0, vwapSum = 0, totTv = 0, upTv = 0, surgeSum = 0;
    let bestPos = null, bestPosScore = -Infinity, bestAny = null, bestAnyRate = -Infinity;

    for (const s of arr) {{
      const r = parseFloat(s[6]);
      const rate = isNaN(r) ? 0 : r;
      const tv = s[10] || 0;
      rateSum += rate;
      const w = Math.sqrt(Math.max(1, tv));
      wSum += w;
      vwapSum += rate * w;
      totTv += tv;

      if (rate > bestAnyRate) {{
        bestAnyRate = rate;
        bestAny = s;
      }}
      if (rate > 0) {{
        upCount++;
        upTv += tv;
        const lScore = rate * Math.log10(10 + tv);
        if (lScore > bestPosScore) {{
          bestPosScore = lScore;
          bestPos = s;
        }}
      }}
      if (rate >= 5) {{
        up5++;
        if (rate >= 10) up10++;
        if (rate >= 20) up20++;
        const lw = Math.min(1.5, Math.max(0.25, Math.log10(1 + tv) / logRef));
        const pts = rate >= 29.5 ? 10 : (rate >= 20 ? 6 : (rate >= 10 ? 3 : 1));
        surgeSum += pts * lw;
      }}
    }}

    const upRatio = upCount / n;
    const breadthGate = Math.min(1.0, Math.max(0.25, upRatio / 0.45));
    const rawSurge = (surgeSum / Math.pow(n, 0.55)) * breadthGate;
    const avgRate = rateSum / n;
    const vwapRate = wSum > 0 ? (vwapSum / wSum) : avgRate;
    const effRate = 0.5 * avgRate + 0.5 * vwapRate;
    const upTvShare = upTv / Math.max(1, totTv);
    const rawUpTv = Math.log10(1 + upTv / Math.pow(n, 0.3)) * (0.7 + 0.3 * upTvShare) * breadthGate;

    const leader = bestPos || bestAny;
    const lRate = leader ? (parseFloat(leader[6]) || 0) : 0;
    const lTv = leader ? (leader[10] || 0) : 0;
    const rawLeader = lRate <= 0
      ? 0
      : Math.min(1.2, lRate / 15.0) * Math.min(1.2, Math.log10(1 + lTv) / logRef) * breadthGate;

    stats.push({{
      key,
      name: entry.name,
      color: entry.color || '#38bdf8',
      sectorIdx: entry.sectorIdx,
      n,
      upPct: Math.round(upRatio * 100),
      upRatio,
      avgRate,
      effRate,
      up5,
      up10,
      up20,
      upTv,
      upTvShare,
      leader,
      lRate,
      rawSurge,
      rawUpTv,
      rawLeader,
    }});
  }}

  let maxS = 0, maxT = 0, maxL = 0;
  for (const x of stats) {{
    if (x.rawSurge > maxS) maxS = x.rawSurge;
    if (x.rawUpTv > maxT) maxT = x.rawUpTv;
    if (x.rawLeader > maxL) maxL = x.rawLeader;
  }}
  maxS = maxS || 1;
  maxT = maxT || 1;
  maxL = maxL || 1;

  for (const x of stats) {{
    const s1 = 35 * (0.7 * (x.rawSurge / maxS) + 0.3 * Math.min(1.0, x.rawSurge / 3.0));
    let s2 = 25 * (0.5 * x.upRatio + 0.5 * Math.max(0.0, Math.min(1.0, x.effRate / 4.5)));
    if (x.avgRate < 0) s2 *= 0.4;
    const s3 = 25 * (0.75 * (x.rawUpTv / maxT) + 0.25 * x.upTvShare);
    const s4 = 15 * (0.6 * (x.rawLeader / maxL) + 0.4 * Math.min(1.0, x.rawLeader));
    x.score = Math.round(Math.max(0, Math.min(100, s1 + s2 + s3 + s4)));
  }}

  stats.sort((a, b) => (b.score - a.score) || (b.effRate - a.effRate));
  return stats;
}}

function renderLeaders() {{
  const secMap = new Map();
  const themeMap = new Map();

  for (const s of STOCKS) {{
    if (s[3] === SPAC_IDX) continue;
    if (state.market !== 'all' && String(s[2]) !== state.market) continue;

    if (!secMap.has(s[3])) {{
      secMap.set(s[3], {{
        name: SECTORS[s[3]].name,
        color: SECTORS[s[3]].color,
        sectorIdx: s[3],
        items: [],
      }});
    }}
    secMap.get(s[3]).items.push(s);

    for (const t of (s[9] || [])) {{
      if (!themeMap.has(t)) {{
        themeMap.set(t, {{ name: t, color: '#f59e0b', sectorIdx: null, items: [] }});
      }}
      themeMap.get(t).items.push(s);
    }}
  }}

  const topSectors = scoreLeaderGroups(secMap, 3).slice(0, 2);
  const topThemes = scoreLeaderGroups(themeMap, 4).slice(0, 2);
  CURRENT_TOP_THEMES = topThemes.map(t => t.name);

  function buildCard(item, rank, kind) {{
    if (!item) return '';
    const isSector = kind === 'sector';
    const isActive = isSector
      ? (state.selectedSector === item.sectorIdx && state.selectedTheme === null && !state.search.trim())
      : (state.selectedTheme === item.name);
    const onClickJs = isSector
      ? `focusLeaderSector(${{item.sectorIdx}})`
      : `focusLeaderTheme(decodeURIComponent('${{encodeURIComponent(item.name)}}'))`;
    const surgeTxt = item.up20 > 0
      ? `+10%↑ ${{item.up10}}개 (+20%↑ ${{item.up20}})`
      : (item.up10 > 0 ? `+10%↑ ${{item.up10}}개` : `+5%↑ ${{item.up5}}개`);
    const avgHtml = item.avgRate > 0
      ? `<span class="rate-up">+${{item.avgRate.toFixed(2)}}%</span>`
      : (item.avgRate < 0 ? `<span class="rate-down">${{item.avgRate.toFixed(2)}}%</span>` : '0.00%');
    const leaderHtml = item.leader
      ? `대장 <strong>${{esc(item.leader[1])}}</strong> ${{fmtRate(item.leader[6])}} · ${{fmtTradingVal(item.leader[10])}}`
      : '-';

    return `
      <div class="leader-card ${{isActive ? 'active' : ''}}" onclick="${{onClickJs}}" title="클릭하면 해당 ${{isSector ? '섹터' : '테마'}} 종목을 등락률 높은 순으로 조회합니다">
        <div class="leader-top">
          <span class="leader-kind">
            <span class="rank-pill ${{rank === 2 ? 'r2' : ''}}">${{rank}}위</span>
            <span>실시간 주도 ${{isSector ? '섹터' : '테마'}}</span>
          </span>
          <span class="score-badge">주도력 ${{item.score}}점</span>
        </div>
        <div class="leader-name">
          <span class="sec-dot" style="background:${{item.color}}"></span>
          <span>${{esc(item.name)}}</span>
        </div>
        <div class="leader-metrics">
          <span>평균 ${{avgHtml}}</span>
          <span>· 상승 ${{item.upPct}}%</span>
          <span>· ${{surgeTxt}}</span>
          <span>· 상승대금 ${{fmtTradingVal(item.upTv)}}</span>
        </div>
        <div class="leader-stock">${{leaderHtml}}</div>
      </div>
    `;
  }}

  const cardsHtml = [
    buildCard(topSectors[0], 1, 'sector'),
    buildCard(topSectors[1], 2, 'sector'),
    buildCard(topThemes[0], 1, 'theme'),
    buildCard(topThemes[1], 2, 'theme'),
  ].join('');

  document.getElementById('leadersRow').innerHTML = cardsHtml;
}}

function renderSectorGrid(baseList) {{
  const counts = new Array(SECTORS.length).fill(0);
  const kospiCounts = new Array(SECTORS.length).fill(0);
  const upCounts = new Array(SECTORS.length).fill(0);
  const dnCounts = new Array(SECTORS.length).fill(0);
  const caps = new Array(SECTORS.length).fill(0);
  for (const s of baseList) {{
    const idx = s[3];
    counts[idx]++;
    if (s[2] === 0) kospiCounts[idx]++;
    caps[idx] += s[4];
    const r = parseFloat(s[6]);
    if (!isNaN(r)) {{
      if (r > 0) upCounts[idx]++;
      else if (r < 0) dnCounts[idx]++;
    }}
  }}
  const maxCount = Math.max(1, ...counts);

  let html = '';
  SECTORS.forEach((sec, idx) => {{
    if (state.hideSpac && idx === SPAC_IDX) return;
    const c = counts[idx];
    const kp = kospiCounts[idx];
    const kd = c - kp;
    const up = upCounts[idx];
    const dn = dnCounts[idx];
    const active = state.selectedSector === idx ? 'active' : '';
    const special = sec.special ? 'special' : '';
    const pct = Math.round((c / maxCount) * 100);
    html += `
      <div class="sec-card ${{active}} ${{special}}" onclick="selectSector(${{idx}})">
        <div class="sec-top">
          <div class="sec-name">
            <span class="sec-dot" style="background:${{sec.color}}"></span>
            <span>${{esc(sec.name)}}</span>
            ${{sec.special ? '<span class="special-tag">별도</span>' : ''}}
            <span class="updown-mini" title="상승 ${{up}}종목 / 하락 ${{dn}}종목"><span class="up-cnt">▲${{up}}</span><span class="dn-cnt">▼${{dn}}</span></span>
          </div>
          <div class="sec-count">${{c}}</div>
        </div>
        <div class="sec-meta">
          <span>코스피 ${{kp}} · 코스닥 ${{kd}}</span>
          <span>${{fmtCap(caps[idx])}}</span>
        </div>
        <div class="sec-bar-bg">
          <div class="sec-bar" style="width:${{pct}}%;background:${{sec.color}}"></div>
        </div>
      </div>
    `;
  }});
  document.getElementById('sectorGrid').innerHTML = html;
}}

function renderRow(s, showSectorCol = false) {{
  const mktBadge = s[2] === 0
    ? '<span class="mkt-badge mkt-kospi">KOSPI</span>'
    : '<span class="mkt-badge mkt-kosdaq">KOSDAQ</span>';
  const allThemes = (s[9] || []).slice();
  const sq = state.search.trim().toLowerCase();
  allThemes.sort((a, b) => {{
    const aPri = (a === state.selectedTheme ? 3 : (sq && a.toLowerCase().includes(sq) ? 2 : (CURRENT_TOP_THEMES.includes(a) ? 1 : 0)));
    const bPri = (b === state.selectedTheme ? 3 : (sq && b.toLowerCase().includes(sq) ? 2 : (CURRENT_TOP_THEMES.includes(b) ? 1 : 0)));
    return (bPri - aPri);
  }});
  const shown = allThemes.slice(0, 4);
  const extraCnt = allThemes.length - shown.length;
  const themesHtml = shown.map(t => {{
    const act = state.selectedTheme === t ? 'active' : '';
    return `<span class="theme-chip ${{act}}" onclick="selectTheme(decodeURIComponent('${{encodeURIComponent(t)}}'), '${{s[0]}}')">${{esc(t)}}</span>`;
  }}).join('') + (extraCnt > 0 ? `<span class="theme-more" title="${{esc(allThemes.join(', '))}}">+${{extraCnt}}</span>` : '');

  const sec = SECTORS[s[3]];
  const sectorTd = showSectorCol
    ? `<td><span class="sec-mini-chip" onclick="selectSector(${{s[3]}})" title="클릭하면 해당 섹터로 이동"><span class="sec-dot" style="background:${{sec.color}}"></span>${{esc(sec.name)}}</span></td>`
    : '';
  const rowCls = (state.highlightCode && state.highlightCode === s[0]) ? 'row-highlight' : '';

  return `
    <tr class="${{rowCls}}">
      <td>
        <a class="stock-link" href="https://finance.naver.com/item/main.naver?code=${{s[0]}}" target="_blank" rel="noopener">${{esc(s[1])}}</a>
        <span class="code-txt">${{s[0]}}</span>
      </td>
      <td>${{mktBadge}}</td>
      ${{sectorTd}}
      <td class="num">${{fmtCap(s[4])}}</td>
      <td class="num">${{s[5] ? esc(s[5]) + '원' : '-'}}</td>
      <td class="num">${{fmtRate(s[6])}}</td>
      <td class="num">${{fmtTradingVal(s[10])}}</td>
      <td class="sub-ind">${{esc(s[7])}}</td>
      <td><div class="theme-wrap">${{themesHtml}}</div></td>
      <td class="prod-txt" title="${{esc(s[8])}}">${{esc(s[8])}}</td>
    </tr>
  `;
}}

function renderContent(filtered) {{
  const area = document.getElementById('contentArea');
  if (filtered.length === 0) {{
    area.innerHTML = '<div class="empty-state">조건에 해당하는 종목이 없습니다.</div>';
    return;
  }}

  // Unified single-table view when a Theme is selected (do NOT split by sector)
  if (state.selectedTheme !== null) {{
    const sorted = sortList(filtered);
    const kp = sorted.filter(x => x[2] === 0).length;
    const kd = sorted.length - kp;
    let upCnt = 0, dnCnt = 0;
    for (const x of sorted) {{
      const r = parseFloat(x[6]);
      if (!isNaN(r)) {{
        if (r > 0) upCnt++;
        else if (r < 0) dnCnt++;
      }}
    }}
    const rowsHtml = sorted.map(s => renderRow(s, true)).join('');
    area.innerHTML = `
      <section class="section-block">
        <div class="section-head">
          <div class="section-head-left">
            <span class="sec-dot" style="background:#f59e0b;width:11px;height:11px"></span>
            <span class="section-title">테마 · ${{esc(state.selectedTheme)}}</span>
            <span class="updown-mini section-updown" title="상승 ${{upCnt}}종목 / 하락 ${{dnCnt}}종목"><span class="up-cnt">▲${{upCnt}}</span><span class="dn-cnt">▼${{dnCnt}}</span></span>
            <span class="section-desc">섹터 구분 없이 테마 내 전 종목 통합 정렬</span>
          </div>
          <div class="section-head-left">
            <span class="section-badge">총 ${{sorted.length}}개 (코스피 ${{kp}} / 코스닥 ${{kd}})</span>
            <button class="btn" style="padding:4px 10px;font-size:0.78rem" onclick="resetAllFilters()">전체 섹터 보기</button>
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>종목명 / 코드</th>
                <th>시장</th>
                <th>섹터</th>
                <th class="num th-sort ${{state.headerSort === 'cap' ? 'active' : ''}}" onclick="toggleHeaderSort('cap')" title="클릭: 시가총액 내림차순 / 재클릭: 원래대로">시가총액<span class="sort-ico">${{state.headerSort === 'cap' ? '▼' : '⇅'}}</span></th>
                <th class="num">현재가</th>
                <th class="num th-sort ${{state.headerSort === 'rate' ? 'active' : ''}}" onclick="toggleHeaderSort('rate')" title="클릭: 등락률 내림차순 / 재클릭: 원래대로">등락률<span class="sort-ico">${{state.headerSort === 'rate' ? '▼' : '⇅'}}</span></th>
                <th class="num th-sort ${{state.headerSort === 'tv' ? 'active' : ''}}" onclick="toggleHeaderSort('tv')" title="클릭: 당일 거래대금 내림차순 / 재클릭: 원래대로">거래대금<span class="sort-ico">${{state.headerSort === 'tv' ? '▼' : '⇅'}}</span></th>
                <th>세부업종</th>
                <th>관련 테마</th>
                <th>주요제품</th>
              </tr>
            </thead>
            <tbody>${{rowsHtml}}</tbody>
          </table>
        </div>
      </section>
    `;
    return;
  }}

  const bySector = new Map();
  for (const s of filtered) {{
    if (!bySector.has(s[3])) bySector.set(s[3], []);
    bySector.get(s[3]).push(s);
  }}

  let html = '';
  SECTORS.forEach((sec, idx) => {{
    const items = bySector.get(idx);
    if (!items || items.length === 0) return;
    const sorted = sortList(items);
    const kp = sorted.filter(x => x[2] === 0).length;
    const kd = sorted.length - kp;
    let upCnt = 0, dnCnt = 0;
    for (const x of sorted) {{
      const r = parseFloat(x[6]);
      if (!isNaN(r)) {{
        if (r > 0) upCnt++;
        else if (r < 0) dnCnt++;
      }}
    }}
    const showAll = state.selectedSector === idx || state.search.trim().length > 0 || state.expandedSectors.has(idx);
    const limit = showAll ? sorted.length : Math.min(20, sorted.length);
    const rowsHtml = sorted.slice(0, limit).map(s => renderRow(s, false)).join('');
    const remaining = sorted.length - limit;

    html += `
      <section class="section-block ${{sec.special ? 'special' : ''}}">
        <div class="section-head">
          <div class="section-head-left">
            <span class="sec-dot" style="background:${{sec.color}};width:11px;height:11px"></span>
            <span class="section-title">${{esc(sec.name)}}</span>
            <span class="updown-mini section-updown" title="상승 ${{upCnt}}종목 / 하락 ${{dnCnt}}종목"><span class="up-cnt">▲${{upCnt}}</span><span class="dn-cnt">▼${{dnCnt}}</span></span>
            ${{sec.special ? '<span class="special-tag">별도 섹터</span>' : ''}}
            <span class="section-desc">${{esc(sec.desc)}}</span>
          </div>
          <div class="section-head-left">
            <span class="section-badge">총 ${{sorted.length}}개 (코스피 ${{kp}} / 코스닥 ${{kd}})</span>
            ${{state.selectedSector !== idx ? `<button class="btn" style="padding:4px 10px;font-size:0.78rem" onclick="selectSector(${{idx}})">이 섹터만 보기</button>` : ''}}
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>종목명 / 코드</th>
                <th>시장</th>
                <th class="num th-sort ${{state.headerSort === 'cap' ? 'active' : ''}}" onclick="toggleHeaderSort('cap')" title="클릭: 시가총액 내림차순 / 재클릭: 원래대로">시가총액<span class="sort-ico">${{state.headerSort === 'cap' ? '▼' : '⇅'}}</span></th>
                <th class="num">현재가</th>
                <th class="num th-sort ${{state.headerSort === 'rate' ? 'active' : ''}}" onclick="toggleHeaderSort('rate')" title="클릭: 등락률 내림차순 / 재클릭: 원래대로">등락률<span class="sort-ico">${{state.headerSort === 'rate' ? '▼' : '⇅'}}</span></th>
                <th class="num th-sort ${{state.headerSort === 'tv' ? 'active' : ''}}" onclick="toggleHeaderSort('tv')" title="클릭: 당일 거래대금 내림차순 / 재클릭: 원래대로">거래대금<span class="sort-ico">${{state.headerSort === 'tv' ? '▼' : '⇅'}}</span></th>
                <th>세부업종</th>
                <th>관련 테마</th>
                <th>주요제품</th>
              </tr>
            </thead>
            <tbody>${{rowsHtml}}</tbody>
          </table>
        </div>
        ${{remaining > 0 ? `
          <div class="more-bar">
            <button class="btn" onclick="expandSector(${{idx}})">나머지 ${{remaining}}개 종목 모두 펼치기</button>
          </div>
        ` : ''}}
      </section>
    `;
  }});

  area.innerHTML = html;
}}

function render() {{
  const baseList = getFilteredStocks(true);
  renderMarketTrend();
  renderLeaders();
  const filtered = getFilteredStocks(false);
  renderSectorGrid(baseList);
  renderContent(filtered);
  document.getElementById('btnResetSector').style.display = (state.selectedSector !== null || state.selectedTheme !== null || state.search.trim()) ? 'inline-block' : 'none';
  document.getElementById('clearSearch').style.display = state.search ? 'block' : 'none';
}}

window.resetAllFilters = function() {{
  state.selectedSector = null;
  state.selectedTheme = null;
  state.highlightCode = null;
  state.search = '';
  document.getElementById('searchInput').value = '';
  state.headerSort = null;
  document.getElementById('sortSelect').value = state.sort;
  render();
}};

window.focusLeaderSector = function(idx) {{
  state.highlightCode = null;
  if (state.selectedSector === idx && state.selectedTheme === null && !state.search.trim()) {{
    state.selectedSector = null;
    state.headerSort = null;
    document.getElementById('sortSelect').value = state.sort;
  }} else {{
    state.selectedSector = idx;
    state.selectedTheme = null;
    state.search = '';
    document.getElementById('searchInput').value = '';
    state.headerSort = 'rate';
    document.getElementById('sortSelect').value = 'rate';
  }}
  render();
  if (state.selectedSector !== null) {{
    document.getElementById('contentArea').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }}
}};

window.focusLeaderTheme = function(term) {{
  state.highlightCode = null;
  if (state.selectedTheme === term) {{
    state.selectedTheme = null;
    state.headerSort = null;
    document.getElementById('sortSelect').value = state.sort;
  }} else {{
    state.selectedTheme = term;
    state.selectedSector = null;
    state.search = '';
    document.getElementById('searchInput').value = '';
    state.headerSort = 'rate';
    document.getElementById('sortSelect').value = 'rate';
  }}
  render();
  if (state.selectedTheme !== null) {{
    document.getElementById('contentArea').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }}
}};

window.selectTheme = function(term, fromCode = null) {{
  const hadSearch = state.search.trim().length > 0;
  if (state.selectedTheme === term && !hadSearch) {{
    state.selectedTheme = null;
    state.highlightCode = null;
  }} else {{
    state.selectedTheme = term;
    state.selectedSector = null;
    state.search = '';
    document.getElementById('searchInput').value = '';
    state.highlightCode = fromCode || null;
  }}
  render();
  if (state.selectedTheme !== null) {{
    document.getElementById('contentArea').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }}
}};

window.selectSector = function(idx) {{
  state.highlightCode = null;
  state.selectedSector = (state.selectedSector === idx && state.selectedTheme === null) ? null : idx;
  state.selectedTheme = null;
  render();
  if (state.selectedSector !== null) {{
    document.getElementById('contentArea').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }}
}};

window.expandSector = function(idx) {{
  state.expandedSectors.add(idx);
  render();
}};

window.toggleHeaderSort = function(field) {{
  state.headerSort = (state.headerSort === field) ? null : field;
  document.getElementById('sortSelect').value = state.headerSort || state.sort;
  render();
}};

window.quickSearch = function(term) {{
  state.search = term;
  state.selectedSector = null;
  document.getElementById('searchInput').value = term;
  render();
}};

// Events
let searchTimer = null;
document.getElementById('searchInput').addEventListener('input', e => {{
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {{
    state.search = e.target.value;
    if (state.search.trim()) {{
      state.selectedSector = null;
      state.selectedTheme = null;
      state.highlightCode = null;
    }}
    render();
  }}, 120);
}});
document.getElementById('clearSearch').addEventListener('click', () => {{
  state.search = '';
  document.getElementById('searchInput').value = '';
  render();
}});
document.querySelectorAll('#marketFilter .pill').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('#marketFilter .pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.market = btn.dataset.mkt;
    render();
  }});
}});
document.getElementById('sortSelect').addEventListener('change', e => {{
  state.sort = e.target.value;
  state.headerSort = null;
  render();
}});
document.getElementById('hideSpac').addEventListener('change', e => {{
  state.hideSpac = e.target.checked;
  if (state.hideSpac && state.selectedSector === SPAC_IDX) state.selectedSector = null;
  render();
}});
document.getElementById('btnResetSector').addEventListener('click', () => resetAllFilters());
document.getElementById('btnTheme').addEventListener('click', () => {{
  document.body.classList.toggle('light');
  document.getElementById('btnTheme').textContent = document.body.classList.contains('light') ? '다크 모드' : '라이트 모드';
}});
document.getElementById('btnCsv').addEventListener('click', () => {{
  const rows = sortList(getFilteredStocks(false));
  const header = ['섹터', '시장', '종목코드', '종목명', '시가총액(억원)', '현재가', '등락률(%)', '거래대금(백만원)', '세부업종', '관련테마', '주요제품'];
  const csvLines = [header.join(',')];
  for (const s of rows) {{
    const cols = [
      SECTORS[s[3]].name,
      s[2] === 0 ? 'KOSPI' : 'KOSDAQ',
      '="' + s[0] + '"',
      s[1],
      s[4],
      s[5],
      s[6],
      s[10] || 0,
      s[7],
      (s[9] || []).join(' / '),
      s[8]
    ].map(v => '"' + String(v ?? '').replace(/"/g, '""') + '"');
    csvLines.push(cols.join(','));
  }}
  const blob = new Blob(['\\uFEFF' + csvLines.join('\\n')], {{ type: 'text/csv;charset=utf-8;' }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'krx_all_stocks_by_sector.csv';
  a.click();
  URL.revokeObjectURL(url);
}});

async function fetchLiveFromWorker() {{
  const base = LIVE_API_BASE.replace(/\\/+$/, '');
  const ts = Date.now();
  const [trendRes, kpRes, kdRes] = await Promise.all([
    fetch(`${{base}}/api/trend?t=${{ts}}`, {{ cache: 'no-store' }}),
    fetch(`${{base}}/api/prices?market=KOSPI&t=${{ts}}`, {{ cache: 'no-store' }}),
    fetch(`${{base}}/api/prices?market=KOSDAQ&t=${{ts}}`, {{ cache: 'no-store' }}),
  ]);
  if (!trendRes.ok || !kpRes.ok || !kdRes.ok) throw new Error('Worker HTTP error');
  const [trendData, kpData, kdData] = await Promise.all([
    trendRes.json(),
    kpRes.json(),
    kdRes.json(),
  ]);
  return {{
    updated_at: trendData.updated_at || kpData.updated_at || kdData.updated_at,
    market_trend: trendData.market_trend,
    prices: Object.assign({{}}, kpData.prices || {{}}, kdData.prices || {{}}),
  }};
}}

async function refreshPrices(isManual = false) {{
  const btn = document.getElementById('btnRefresh');
  if (isManual) {{
    btn.disabled = true;
    btn.textContent = '실시간 갱신 중...';
  }}
  try {{
    let data = null;
    let usedLive = false;
    if (LIVE_API_BASE) {{
      try {{
        data = await fetchLiveFromWorker();
        usedLive = true;
      }} catch (e) {{
        // Fallback to static prices.json if live worker is temporarily unavailable
        const res = await fetch('./prices.json?t=' + Date.now(), {{ cache: 'no-store' }});
        if (!res.ok) throw e;
        data = await res.json();
      }}
    }} else {{
      const res = await fetch('./prices.json?t=' + Date.now(), {{ cache: 'no-store' }});
      if (!res.ok) throw new Error('HTTP ' + res.status);
      data = await res.json();
    }}
    // Never roll back to an older cached snapshot
    if (!usedLive && data.updated_at && CURRENT_UPDATED_AT && data.updated_at < CURRENT_UPDATED_AT) {{
      if (isManual) {{
        btn.textContent = '이미 최신 시세입니다';
        setTimeout(() => {{
          btn.textContent = '시세 새로고침';
          btn.disabled = false;
        }}, 1800);
      }}
      return;
    }}
    const map = data.prices || {{}};
    let updated = 0;
    for (const s of STOCKS) {{
      const p = map[s[0]];
      if (p) {{
        s[4] = p[0];
        s[5] = p[1];
        s[6] = p[2];
        if (p.length > 3) s[10] = p[3];
        updated++;
      }}
    }}
    if (data.market_trend) {{
      MARKET_TREND = data.market_trend;
    }}
    if (data.updated_at) {{
      CURRENT_UPDATED_AT = data.updated_at;
      document.getElementById('updatedAt').textContent = data.updated_at;
    }}
    render();
    if (isManual) {{
      btn.textContent = `갱신 완료 (${{updated}}종목)`;
      setTimeout(() => {{
        btn.textContent = '시세 새로고침';
        btn.disabled = false;
      }}, 2000);
    }}
  }} catch (err) {{
    if (isManual) {{
      btn.textContent = '갱신 실패 (재시도)';
      setTimeout(() => {{
        btn.textContent = '시세 새로고침';
        btn.disabled = false;
      }}, 2500);
    }}
  }}
}}

document.getElementById('btnRefresh').addEventListener('click', () => refreshPrices(true));

render();
refreshPrices(false);
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return len(html_doc)


def main():
    with open(RAW_PATH, encoding="utf-8") as f:
        stocks = json.load(f)

    if len(stocks) < 2000:
        raise RuntimeError(f"Safety abort: refusing to build index.html with only {len(stocks)} stocks (< 2000)!")

    groups = defaultdict(list)
    for s in stocks:
        sec = classify(s)
        s["sector"] = sec
        groups[sec].append(s)

    size = build_html(stocks)
    print(f"Generated {OUT_HTML} ({size/1024:.1f} KB) with {len(stocks)} stocks across {len(groups)} sectors\n")
    for m in SECTOR_META:
        sec = m[0]
        items = sorted(groups[sec], key=lambda x: -x["market_cap"])
        kp = sum(1 for x in items if x["market"] == "KOSPI")
        kd = len(items) - kp
        top6 = ", ".join(x["name"] for x in items[:6])
        print(f"[{sec:14s}] {len(items):4d} (코스피 {kp:3d} / 코스닥 {kd:3d}) | Top: {top6}")


if __name__ == "__main__":
    main()
