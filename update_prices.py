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
            # [marketCap(억원), closePrice, fluctuationsRatio]
            prices[code] = [
                mv,
                str(s.get("closePrice", "")),
                str(s.get("fluctuationsRatio", "")),
            ]

    payload = {
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
        "count": len(prices),
        "prices": prices,
    }
    with open(PRICES_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Updated {PRICES_PATH} ({len(prices)} items) in {time.time()-t0:.1f}s at {payload['updated_at']}")


if __name__ == "__main__":
    main()
