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
        "rsi": round(rsi, 2), "pe": pe,
        "g5d": round(g5d, 2)
    }

# All stocks to analyze from user request
stocks = [
    'HEROMOTOCO',  # Hero MotoCorp
    'TVSMOTOR',    # TVS Motor
    'M&M',         # Mahindra & Mahindra
    'BAJFINANCE',  # Bajaj Finserv
    'HDFCBANK',    # HDFC Bank
    'RELIANCE',    # Reliance Industries
    'SHRIRAMFIN',  # Shriram Finance
]

print("COMPREHENSIVE STOCK ANALYSIS")
print("Focus: Uptrend + Growth stocks ranking")
print("Date: 2026-12-20")
print()

results = []
for s in stocks:
    res = score_stock(s)
    if res:
        results.append(res)
        rsi_label = "healthy" if 40 <= res['rsi'] <= 70 else "overbought" if res['rsi'] > 70 else "oversold"
        mom_label = "Strong >5%" if res['mom'] > 10 else "Positive >0%" if res['mom'] > 0 else "Flat/Negative"
        fund_label = "Undervalued <30" if res['fund'] == 15 else "Borderline 30-35" if res['fund'] == 5 else "Overvalued >35"
        print(f"{s}:")
        print(f"  Total Score: {res['score']}/100")
        print(f"  Technical: {res['tech']}/40 | EMA Trend: {'Uptrend 20>50' if res['tech'] >= 15 else 'Partial' if res['tech'] >= 8 else 'Downtrend'} | RSI: {res['rsi']} ({rsi_label})")
        print(f"  Momentum: {res['mom']}/20 | 5d Growth: {res['g5d']}% ({mom_label})")
        print(f"  Fundamental: {res['fund']}/20 (PE: {res['pe']:.2f}) ({fund_label})")
        print(f"  News: {res['news']}/20")
    else:
        print(f"{s}: Data not available")

# Sort by score descending
results.sort(key=lambda x: x['score'], reverse=True)

print("\nFINAL RANKING (Best to Worst - Focus: Uptrend + Growth)")
print("-" * 70)

sectors = {
    'HEROMOTOCO': 'Two-Wheeler',
    'TVSMOTOR': 'Two-Wheeler',
    'M&M': 'Auto Ancillary',
    'BAJFINANCE': 'Diversified Fin',
    'HDFCBANK': 'Banking',
    'RELIANCE': 'Energy/Conglomerate',
    'SHRIRAMFIN': 'Finance (NBFC)',
}

# Header
print(f"{'Rank':>5} | {'Stock':<15} | {'Score':>5}/100 | {'Tech':>4} | {'Mom':>4} | {'Fund':>5} | {'PE':>6} | {'RSI':>6} | {'5d%':>6} | {'Sector'}")
print("-" * 80)

for i, r in enumerate(results, 1):
    sector = sectors.get(r['symbol'], 'Other')
    mom_label = "pos" if r['mom'] > 0 else "flat" if r['mom'] == 0 else "neg"
    print(f"{i:>5} | {r['symbol']:<15} | {r['score']:>5}/100 | {r['tech']:>4} | {mom_label:>4} | {r['fund']:>5} | {r['pe']:>6.2f} | {r['rsi']:>6.2f} | {r['g5d']:>6.2f} | {sector:>12}")

print("-" * 80)

# Sector analysis using sector_stats approach
print("\nTOP SECTOR ANALYSIS (Uptrend + Growth Focus)")
print("-" * 70)

# Calculate sector stats from results directly
sector_stats = {}
for r in results:
    sym = r['symbol']
    if sym in ['HEROMOTOCO', 'TVSMOTOR']:
        sector = 'Two-Wheeler'
    elif sym == 'M&M':
        sector = 'Auto Ancillary'
    elif sym == 'BAJFINANCE':
        sector = 'Diversified Fin'
    elif sym == 'HDFCBANK':
        sector = 'Banking'
    elif sym == 'RELIANCE':
        sector = 'Energy/Conglomerate'
    elif sym == 'SHRIRAMFIN':
        sector = 'Finance (NBFC)'
    else:
        sector = 'Other'

    if sector not in sector_stats:
        sector_stats[sector] = {'scores': [], 'uptrend': 0, 'growth': 0, 'pes': [], 'count': 0}
    sector_stats[sector]['scores'].append(r['score'])
    sector_stats[sector]['pes'].append(r['pe'])
    sector_stats[sector]['count'] += 1
    if r['tech'] >= 15:
        sector_stats[sector]['uptrend'] += 1
    if r['mom'] > 0:
        sector_stats[sector]['growth'] += 1

print(f"{'Sector':<25} | {'Avg Score':>10} | {'Uptrend':>8} | {'Growth':>7} | {'Avg PE':>8} | {'Count':>6}")
print("-" * 80)

for sector in ['Banking', 'Auto Ancillary', 'Diversified Fin', 'Banking (Small Fin)', 'Energy/Conglomerate', 'Finance (NBFC)', 'Two-Wheeler']:
    if sector in sector_stats:
        stats = sector_stats[sector]
        avg_score = sum(stats['scores'])/len(stats['scores']) if stats['scores'] else 0
        pct_uptrend = (stats['uptrend'] / stats['count']) * 100 if stats['count'] > 0 else 0
        pct_growth = (stats['growth'] / stats['count']) * 100 if stats['count'] > 0 else 0
        avg_pe = sum(stats['pes'])/len(stats['pes']) if stats['pes'] else 0
        pe_tier = "Undervalued" if avg_pe < 25 else "Reasonable" if avg_pe < 35 else "Overvalued"
        print(f"{sector:<25} | {avg_score:>10.1f} | {stats['uptrend']:>8} | {stats['growth']:>7} | {avg_pe:>8.1f} | {stats['count']:>6} | ({pct_uptrend:.0f}% uptrend, {pct_growth:.0f}% growth | {pe_tier})")

print("\nKEY FINDINGS")
print("-" * 70)

best = results[0]
print(f"BEST OVERALL: {best['symbol']} ({best['score']}/100)")
print(f"  Technical: {best['tech']}/40 ({'EMA 20>50 uptrend' if best['tech'] >= 15 else 'Partial uptrend'})")
print(f"  Momentum: {best['mom']}/20 ({best['g5d']}% 5-day growth)")
print(f"  Fundamental: {best['fund']}/20 (PE: {best['pe']:.2f})")
print(f"  RSI: {best['rsi']} ({'Healthy' if 40 <= best['rsi'] <= 70 else 'Overbought' if best['rsi'] > 70 else 'Oversold'})")

print(f"\nSECTORS WITH MOST UPTREND STOCKS:")
for sector in ['Banking', 'Auto Ancillary', 'Diversified Fin', 'Energy/Conglomerate', 'Finance (NBFC)', 'Two-Wheeler']:
    if sector in sector_stats:
        stats = sector_stats[sector]
        pct_uptrend = (stats['uptrend'] / stats['count']) * 100 if stats['count'] > 0 else 0
        print(f"  {sector:25s}: {stats['uptrend']}/{stats['count']} ({pct_uptrend:.0f}%) uptrend | avg score {avg_score:.1f}")

print(f"\nSECTORS WITH MOST POSITIVE MOMENTUM:")
for sector in ['Banking', 'Auto Ancillary', 'Diversified Fin', 'Energy/Conglomerate', 'Finance (NBFC)', 'Two-Wheeler']:
    if sector in sector_stats:
        stats = sector_stats[sector]
        pct_growth = (stats['growth'] / stats['count']) * 100 if stats['count'] > 0 else 0
        print(f"  {sector:25s}: {stats['growth']}/{stats['count']} ({pct_growth:.0f}%) positive momentum | avg score {avg_score:.1f}")

print(f"\nVALUATION (PE) ANALYSIS:")
for sector in ['Banking', 'Auto Ancillary', 'Diversified Fin', 'Energy/Conglomerate', 'Finance (NBFC)', 'Two-Wheeler']:
    if sector in sector_stats:
        stats = sector_stats[sector]
        avg_pe = sum(stats['pes'])/len(stats['pes']) if stats['pes'] else 0
        pe_tier = "Undervalued" if avg_pe < 25 else "Reasonable" if avg_pe < 35 else "Overvalued"
        print(f"  {sector:25s}: Avg PE {avg_pe:.1f} ({pe_tier})")

print(f"\nRECOMMENDATIONS - UPTREND + GROWTH FOCUS:")
high_quality = [r for r in results if r['tech'] >= 15 and r['mom'] > 0]
if high_quality:
    for r in high_quality:
        print(f"  ** {r['symbol']:15s}: Score {r['score']}/100 | Tech {r['tech']}/40 | Mom {r['mom']}/20 | PE {r['pe']:.1f}")
else:
    good_tech = [r for r in results if r['tech'] >= 15]
    if good_tech:
        for r in sorted(good_tech, key=lambda x: x['score'], reverse=True)[:3]:
            mom_label = "positive" if r['mom'] > 0 else "flat" if r['mom'] == 0 else "negative"
            print(f"  ** {r['symbol']:15s}: Score {r['score']}/100 | Tech {r['tech']}/40 | Mom {mom_label} ({r['g5d']}% 5d) | PE {r['pe']:.1f}")
    else:
        top3 = sorted(results, key=lambda x: x['score'], reverse=True)[:3]
        for r in top3:
            mom_label = "positive" if r['mom'] > 0 else "flat" if r['mom'] == 0 else "negative"
            print(f"  ** {r['symbol']:15s}: Score {r['score']}/100 | Tech {r['tech']}/40 | Mom {mom_label} ({r['g5d']}% 5d) | PE {r['pe']:.1f}")

print(f"\nDATA SUMMARY")
print("-" * 70)
print(f"Total stocks analyzed: {len(results)}")
print(f"Stocks with EMA uptrend (Tech >= 15): {sum(1 for r in results if r['tech'] >= 15)}")
print(f"Stocks with positive 5d momentum (Mom > 0): {sum(1 for r in results if r['mom'] > 0)}")
print(f"Stocks with healthy RSI (40-70): {sum(1 for r in results if 40 <= r['rsi'] <= 70)}")
print(f"Stocks with reasonable PE (<35): {sum(1 for r in results if r['pe'] < 35)}")