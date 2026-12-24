"""
Crypto scoring adapted from the 100-point model.
Uses yfinance crypto data (BTC-USD, ETH-USD, etc.).
Note: Crypto markets are 24/7, so "5-day momentum" uses different logic.
"""

import yfinance as yf
import numpy as np
import datetime

def get_ema(closes, p):
    """Exponential Moving Average"""
    k = 2 / (p + 1)
    ema = closes[0]
    for x in closes[1:]:
        ema = x * k + ema * (1 - k)
    return ema

def get_rsi(closes, p=14):
    """Relative Strength Index"""
    if len(closes) < p + 1: return 50
    deltas = np.diff(closes)
    seed = deltas[:p+1]
    up = seed[seed>=0].sum()/p
    down = -seed[seed<0].sum()/p
    rs = up/down if down != 0 else 100
    return 100 - 100/(1+rs)

def score_crypto(sym):
    """
    Score cryptocurrency using adapted 100-point model:
    Technical 40 + Momentum 20 + Fundamental 20 + News 20 = 100

    Crypto adjustments:
    - "Fundamental" uses stock-to-flow like metrics on-chain data availability
    - "News" counts credible crypto news sources
    - Momentum uses log returns over recent periods
    """
    t = yf.Ticker(sym)
    hist = t.history(period="6mo", interval="1d")
    if len(hist) < 30: return None

    closes = hist['Close'].values
    last = closes[-1]

    # === Technicals (40) ===
    e20 = get_ema(closes, 20)
    e50 = get_ema(closes, 50)
    rsi = get_rsi(closes)

    s_tech = 0
    # EMA uptrend: 20 > 50
    if last > e20 > e50: s_tech += 20
    elif last > e20: s_tech += 10
    elif last < e20 < e50: s_tech += 5  # downtrend penalty

    # RSI condition
    if 40 <= rsi <= 70: s_tech += 15  # healthy range
    elif rsi > 70: s_tech -= 5  # overbought penalty
    else: s_tech += 8  # oversold opportunity

    # Trend strength bonus
    if len(closes) > 20:
        trend = (closes[-1] - closes[-21]) / abs(closes[-21]) * 100
        if trend > 20: s_tech += 5  # strong uptrend
        elif trend > 0: s_tech += 2

    # === Momentum (20) ===
    # 7-day momentum for crypto (since 24/7 markets)
    if len(closes) > 8:
        g7d = ((last - closes[-8]) / closes[-8]) * 100
    else:
        g7d = 0

    if g7d > 20: s_mom = 20
    elif g7d > 10: s_mom = 15
    elif g7d > 0: s_mom = 10
    elif g7d > -10: s_mom = 5
    else: s_mom = 0

    # === Fundamental (20) ===
    # Crypto "fundamentals" on-chain metrics where available
    info = t.info

    # Use market cap, supply data
    market_cap = info.get('marketCap', 0)
    total_supply = info.get('totalSupply', 0)
    circulating_supply = info.get('circulatingSupply', 0)

    # Score based on market cap tiers (proxy for adoption/fundamentals)
    if market_cap > 200_000_000_000:  # > $200B - large cap
        s_fund = 20
    elif market_cap > 50_000_000_000:  # $50B-200B - mid cap
        s_fund = 15
    elif market_cap > 10_000_000_000:  # $10B-50B - mid-small
        s_fund = 10
    elif market_cap > 1_000_000_000:   # $1B-10B - small
        s_fund = 5
    else:
        s_fund = 0

    # On-chain activity proxy (if available)
    if circulating_supply and circulating_supply > 0:
        # Simple velocity proxy: price/supply relationship
        price = last
        if price > 0 and market_cap > 0:
            pass  # already captured in tier scoring

    # === News (20) ===
    news = len(t.news)
    # Crypto news can be more frequent; cap at 20
    s_news = min(20, news * 3)  # multiplier adjusted for crypto news frequency

    total = s_tech + s_mom + s_fund + s_news
    return {
        "symbol": sym,
        "score": total,
        "tech": s_tech, "mom": s_mom, "fund": s_fund, "news": s_news,
        "rsi": round(rsi, 2),
        "price": last,
        "market_cap": market_cap,
        "trend_7d": round(((last - closes[-8]) / closes[-8]) * 100, 2) if len(closes) > 8 else 0
    }

# Popular crypto symbols for analysis
crypto_symbols = [
    'BTC-USD',  # Bitcoin
    'ETH-USD',  # Ethereum
    'BNB-USD',  # Binance Coin
    'SOL-USD',  # Solana
    'XRP-USD',  # Ripple
    'ADA-USD',  # Cardano
    'DOGE-USD', # Dogecoin
    'MATIC-USD',# Polygon
]

print("=" * 80)
print("CRYPTO SCORING - Adapted 100-Point Model")
print("=" * 80)
print(f"Note: Crypto markets 24/7; momentum uses 7-day windows")
print(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d')}")
print()

results = []
for sym in crypto_symbols:
    res = score_crypto(sym)
    if res:
        results.append(res)
        print(f"\n{sym}:")
        print(f"  Total Score: {res['score']}/100")
        print(f"  Tech: {res['tech']}/40 | RSI: {res['rsi']} | 7d Trend: {res['trend_7d']}%")
        print(f"  Mom: {res['mom']}/20 | Fund: {res['fund']}/20 | Market Cap: ${res['market_cap']:,.0f}" if res['market_cap'] else f"  Mom: {res['mom']}/20 | Fund: {res['fund']}/20")
        print(f"  News: {res['news']}/20")

# Rank by score
results.sort(key=lambda x: x['score'], reverse=True)

print("\n" + "=" * 80)
print("CRYPTO RANKING (Top Scorers)")
print("=" * 80)
for i, r in enumerate(results[:5], 1):
    print(f"{i}. {r['symbol']:12s} | Score: {r['score']:3d}/100 | Tech:{r['tech']:2d} Mom:{r['mom']:2d} Fund:{r['fund']:2d} News:{r['news']:2d}")

print("\n" + "=" * 80)
print("INTERPRETATION NOTES")
print("=" * 80)
print("""
TECHNICAL (40 pts): EMA trend + RSI health. Crypto often volatile -
    scores reflect trend alignment more than absolute price.

MOMENTUM (20 pts): 7-day return. Crypto can have extreme momentum -
    scores capture moderate moves (>10%) rather than parabolic runs.

FUNDAMENTAL (20 pts): Market cap tiers as adoption proxy.
    Large caps (>$200B) get full points - currently BTC/ETH territory.

NEWS (20 pts): Crypto news frequency. Multiplier adjusted since
    crypto has ~2-3x more daily news than equities.

EXAMPLE INTERPRETATION:
- Score 80+: Strong trend + good momentum + large cap + active news
- Score 60-79: Healthy trend, moderate momentum, mid-cap or mixed signals
- Score 40-59: Weak trend or oversold, could be recovery plays
- Score <40: Downtrend, small cap, or news drought
""")
