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

    s_tech += 15  # Placeholder for vol/breakout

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

# Indigo (InterGlobe Aviation) - NSE symbol
result = score_stock('INDIGO')
if result:
    print(result)
else:
    print("INDIGO not found - trying alternative symbols...")
    # Try variations
    for s in ['INDIGO', '6E', 'INTL']:
        res = score_stock(s)
        if res:
            print(res)
            break
    else:
        print("Could not score INDIGO - may need different symbol or yfinance data unavailable")
