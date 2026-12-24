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

    # Fundamentals (20)
    info = t.info
    pe = info.get('trailingPE', 25)
    s_fund = 15 if pe < 30 else 5

    # News (20)
    news = len(t.news)
    s_news = min(20, news * 4)

    return {
        "symbol": sym,
        "score": s_tech + s_mom + s_fund + s_news,
        "tech": s_tech, "mom": s_mom, "fund": s_fund, "news": s_news,
        "rsi": round(rsi, 2), "pe": pe
    }

# Stocks from user paste: Hero Motocorp, TVS, M&M, Bajaj Finserv, HDFC Bank
stocks = ['HEROMOTOCO', 'TVSMOTOR', 'M&M', 'BAJFINANCE', 'HDFCBANK']

print("=" * 70)
print("ANALYSIS: Stocks from User Paste")
print("=" * 70)
print(f"Stocks: {', '.join(stocks)}")
print(f"Date: 2026-12-20")
print()

results = []
for s in stocks:
    res = score_stock(s)
    if res:
        results.append(res)
        print(f"\n{s}:")
        print(f"  Total Score: {res['score']}/100")
        print(f"  Technical: {res['tech']}/40")
        rsi_label = "healthy" if 40 <= res['rsi'] <= 70 else "overbought" if res['rsi'] > 70 else "oversold"
        print(f"  RSI: {res['rsi']} ({rsi_label})")
        print(f"  Momentum: {res['mom']}/20")
        print(f"  Fundamental: {res['fund']}/20 (PE: {res['pe']:.2f})")
        print(f"  News: {res['news']}/20")
    else:
        print(f"\n{s}: Data not available")

# Rank by score
results.sort(key=lambda x: x['score'], reverse=True)

print("\n" + "=" * 70)
print("RANKING (Best to Worst)")
print("=" * 70)
for i, r in enumerate(results, 1):
    print(f"{i}. {r['symbol']:15s} | Score: {r['score']:3d}/100 | Tech:{r['tech']:2d} Mom:{r['mom']:2d} Fund:{r['fund']:2d} News:{r['news']:2d} | PE: {r['pe']:.2f}")

# Insights
print("\n" + "=" * 70)
print("INSIGHTS")
print("=" * 70)
if len(results) >= 2:
    top = results[0]
    bottom = results[-1]
    print(f"1st: {top['symbol']} ({top['score']}/100)")
    print(f"5th: {bottom['symbol']} ({bottom['score']}/100)")
    gap = top['score'] - bottom['score']
    if gap >= 20:
        print(f"   Large gap ({gap} pts) — clear ranking")
    elif gap >= 10:
        print(f"   Moderate gap ({gap} pts) — good differentiation")
    else:
        print(f"   Tight race ({gap} pts) — all similar quality")

# Sector groupings
print("\nSector groupings:")
print("  • TWO-WHEELERS: HEROMOTOCO, TVSMOTOR")
print("  • AUTO ANCEILLARY/FIN: M&M, BAJFINANCE")
print("  • PRIVATE BANK: HDFCBANK")

# Comparison with earlier scores
print("\nComparison with earlier scoring session:")
earlier_top_scores = {
    'AXISBANK': 85, 'M&M': 85, 'TCS': 75, 'SBI': 75,
    'HDFCBANK': 85, 'IOC': 75, 'INDIGO': 70
}
for r in results:
    earlier = earlier_top_scores.get(r['symbol'], 'N/A')
    print(f"  {r['symbol']:15s}: This scan {r['score']}/100 vs earlier {earlier if earlier != 'N/A' else 'not previously scored'}")
