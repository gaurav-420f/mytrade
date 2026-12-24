import yfinance as yf
import numpy as np

def get_ema(closes, p):
    k = 2 / (p + 1)
    ema = closes[0]
    for x in closes[1:]:
        ema = x * k + ema * (1 - k)
    return ema

def get_rsi(closes, p=14):
    if len(closes) < p + 1: return 50
    deltas = np.diff(closes)
    seed = deltas[:p+1]
    up = seed[seed>=0].sum()/p
    down = -seed[seed<0].sum()/p
    rs = up/down if down != 0 else 100
    return 100 - 100/(1+rs)

def score_stock(sym):
    t = yf.Ticker(sym + ".NS")
    hist = t.history(period="6mo", interval="1d", auto_adjust=False)
    if len(hist) < 50: return None

    closes = hist['Close'].values
    last = closes[-1]

    # Technicals (40)
    e20 = get_ema(closes, 20)
    e50 = get_ema(closes, 50)
    rsi = get_rsi(closes)

    s_tech = 0
    if last > e20 > e50: s_tech += 15
    elif last > e20: s_tech += 8

    if 40 <= rsi <= 70: s_tech += 10
    elif rsi > 70: s_tech -= 5
    else: s_tech += 5

    s_tech += 15 # Placeholder for vol/breakout

    # Momentum (20) - 5d growth
    g5d = ((last - closes[-6]) / closes[-6]) * 100
    s_mom = 20 if g5d > 5 else 10 if g5d > 0 else 0

    # Fundamentals (20) - Explicitly scoring PE
    info = t.info
    pe = info.get('trailingPE', 25)
    # Fundamental scoring:
    # PE < 20 = 20 pts, 20-30 = 15 pts, 30-40 = 10 pts, >40 = 5 pts
    if pe < 20: s_fund = 20
    elif pe < 30: s_fund = 15
    elif pe < 40: s_fund = 10
    else: s_fund = 5

    # News (20)
    news = len(t.news)
    s_news = min(20, news * 4)

    return {
        "symbol": sym,
        "score": s_tech + s_mom + s_fund + s_news,
        "tech": s_tech, "mom": s_mom, "fund": s_fund, "news": s_news,
        "rsi": round(rsi, 2), "pe": pe, "g5d": round(g5d, 2)
    }

# All stocks for comprehensive analysis
stocks = [
    'HEROMOTOCO',  # Hero MotoCorp
    'TVSMOTOR',    # TVS Motor
    'M&M',         # Mahindra & Mahindra
    'BAJAJFINSV',  # Bajaj Finserv (Corrected)
    'HDFCBANK',    # HDFC Bank
    'AUBANK',      # AU Small Finance Bank
    'RELIANCE',    # Reliance Industries
    'SHRIRAMFIN',  # Shriram Finance
]

print("COMPREHENSIVE STOCK ANALYSIS (Corrected for Bajaj Finserv + Explicit Fundamentals)")
print("Date: 2026-12-20")
print()

results = []
for s in stocks:
    res = score_stock(s)
    if res:
        results.append(res)
        print(f"{s}:")
        print(f"  Total Score: {res['score']}/100")
        print(f"  Fundamental Details: PE {res['pe']:.2f} -> {res['fund']}/20 Fundamental Points")
        print(f"  Technical: {res['tech']}/40, Momentum: {res['mom']}/20, News: {res['news']}/20")
    else:
        print(f"{s}: Data not available")

# Rank by score
results.sort(key=lambda x: x['score'], reverse=True)

print("\nFINAL RANKING (Best to Worst)")
print("-" * 75)
print(f"{'Stock':<15} | {'Score':>5}/100 | {'Tech':>4} | {'Mom':>4} | {'Fund':>5} | {'News':>5} | {'PE':>6}")
print("-" * 75)

for r in results:
    print(f"{r['symbol']:<15} | {r['score']:>5}/100 | {r['tech']:>4} | {r['mom']:>4} | {r['fund']:>5} | {r['news']:>5} | {r['pe']:>6.2f}")
