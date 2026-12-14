const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "no-store",
};

const NAVER_HEADERS = {
  "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
  "Referer": "https://m.stock.naver.com/",
};

function kstNowString() {
  const now = new Date(Date.now() + 9 * 60 * 60 * 1000);
  const y = now.getUTCFullYear();
  const m = String(now.getUTCMonth() + 1).padStart(2, "0");
  const d = String(now.getUTCDate()).padStart(2, "0");
  const hh = String(now.getUTCHours()).padStart(2, "0");
  const mm = String(now.getUTCMinutes()).padStart(2, "0");
  const ss = String(now.getUTCSeconds()).padStart(2, "0");
  return `${y}-${m}-${d} ${hh}:${mm}:${ss} KST`;
}

function parseIntSafe(val) {
  const n = parseInt(String(val || "0").replace(/[,+]/g, "").trim(), 10);
  return Number.isNaN(n) ? 0 : n;
}

async function fetchJson(url) {
  const res = await fetch(url, { headers: NAVER_HEADERS });
  if (!res.ok) return null;
  return res.json();
}

async function handleTrend() {
  const markets = ["KOSPI", "KOSDAQ"];
  const results = await Promise.all(
    markets.map(async (mkt) => {
      const [basic, trend] = await Promise.all([
        fetchJson(`https://m.stock.naver.com/api/index/${mkt}/basic`),
        fetchJson(`https://m.stock.naver.com/api/index/${mkt}/trend`),
      ]);
      const p = parseIntSafe(trend?.personalValue);
      const f = parseIntSafe(trend?.foreignValue);
      const inst = parseIntSafe(trend?.institutionalValue);
      return [
        mkt,
        {
          price: String(basic?.closePrice || ""),
          change: String(basic?.compareToPreviousClosePrice || ""),
          rate: String(basic?.fluctuationsRatio || ""),
          bizdate: String(trend?.bizdate || ""),
          personal: p,
          foreign: f,
          institutional: inst,
          etc_corp: -(p + f + inst),
        },
      ];
    })
  );
  return {
    updated_at: kstNowString(),
    market_trend: Object.fromEntries(results),
  };
}

async function handlePrices(market) {
  const mkt = market === "KOSDAQ" ? "KOSDAQ" : "KOSPI";
  const first = await fetchJson(
    `https://m.stock.naver.com/api/stocks/marketValue/${mkt}?page=1&pageSize=100`
  );
  if (!first) return { updated_at: kstNowString(), market: mkt, prices: {} };

  const total = parseInt(first.totalCount || "0", 10);
  const totalPages = Math.min(40, Math.ceil(total / 100));
  const allStocks = [...(first.stocks || [])];

  if (totalPages > 1) {
    const pages = [];
    for (let p = 2; p <= totalPages; p++) {
      pages.push(
        fetchJson(
          `https://m.stock.naver.com/api/stocks/marketValue/${mkt}?page=${p}&pageSize=100`
        )
      );
    }
    const rest = await Promise.all(pages);
    for (const d of rest) {
      if (d && Array.isArray(d.stocks)) allStocks.push(...d.stocks);
    }
  }

  const prices = {};
  for (const s of allStocks) {
    const code = s.itemCode;
    if (!code) continue;
    prices[code] = [
      parseIntSafe(s.marketValue),
      String(s.closePrice || ""),
      String(s.fluctuationsRatio || ""),
      parseIntSafe(s.accumulatedTradingValue),
    ];
  }
  return {
    updated_at: kstNowString(),
    market: mkt,
    count: Object.keys(prices).length,
    prices,
  };
}

export default {
  async fetch(request) {
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }
    const url = new URL(request.url);
    try {
      if (url.pathname === "/api/trend") {
        const data = await handleTrend();
        return new Response(JSON.stringify(data), { headers: CORS_HEADERS });
      }
      if (url.pathname === "/api/prices") {
        const market = (url.searchParams.get("market") || "KOSPI").toUpperCase();
        const data = await handlePrices(market);
        return new Response(JSON.stringify(data), { headers: CORS_HEADERS });
      }
      return new Response(
        JSON.stringify({
          ok: true,
          service: "KRX Realtime Price Proxy",
          endpoints: ["/api/trend", "/api/prices?market=KOSPI", "/api/prices?market=KOSDAQ"],
        }),
        { headers: CORS_HEADERS }
      );
    } catch (err) {
      return new Response(
        JSON.stringify({ error: String(err) }),
        { status: 500, headers: CORS_HEADERS }
      );
    }
  },
};
