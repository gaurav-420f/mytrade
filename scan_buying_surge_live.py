import yfinance as yf
import pandas as pd
import numpy as np
import json
import datetime
import time
import sys

# EMA Calculation
def get_ema(closes, p):
    k = 2 / (p + 1)
    ema = closes[0]
    for x in closes[1:]:
        ema = x * k + ema * (1 - k)
    return ema

# RSI Calculation
def get_rsi(closes, p=14):
    if len(closes) < p + 1: return 50
    deltas = np.diff(closes)
    seed = deltas[:p+1]
    up = seed[seed>=0].sum()/p
    down = -seed[seed<0].sum()/p
    rs = up/down if down != 0 else 100
    return 100 - 100/(1+rs)

# Scoring Logic (same as score_final.py)
def score_stock(sym):
    try:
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
        s_tech += 15 # Breakout placeholder

        # Momentum (20)
        g5d = ((last - closes[-6]) / closes[-6]) * 100
        s_mom = 20 if g5d > 5 else 10 if g5d > 0 else 0

        # Fundamentals (20) - PE tier
        info = t.info
        pe = info.get('trailingPE', 25)
        if pe < 20: s_fund = 20
        elif pe < 30: s_fund = 15
        elif pe < 40: s_fund = 10
        else: s_fund = 5

        # News (20)
        news_len = len(t.news)
        s_news = min(20, news_len * 4)

        return {
            "symbol": sym,
            "score": s_tech + s_mom + s_fund + s_news,
            "tech": s_tech, "mom": s_mom, "fund": s_fund, "news": s_news,
            "pe": pe, "rsi": round(rsi, 2), "price": round(last, 2), "change": round(g5d, 2)
        }
    except:
        return None

# List of stocks to scan (Expanded Universe including user-provided Small/Mid-caps)
universe = [
    # Nifty 100
    'RELIANCE', 'TCS', 'HDFCBANK', 'ICICIBANK', 'BHARTIARTL', 'SBIN', 'INFY', 'LICI', 'ITC', 'HINDUNILVR',
    'LT', 'BAJFINANCE', 'HCLTECH', 'MARUTI', 'SUNPHARMA', 'ADANIENT', 'KOTAKBANK', 'TITAN', 'AXISBANK', 'ADANIPORTS',
    'ULTRACEMCO', 'ASIANPAINT', 'NTPC', 'POWERGRID', 'M&M', 'TATASTEEL', 'BAJAJFINSV', 'ONGC', 'ADANIPOWER', 'TATAMOTORS',
    'JSWSTEEL', 'COALINDIA', 'VBL', 'TRENT', 'LTIM', 'GRASIM', 'SBILIFE', 'BEL', 'INDIGO', 'NESTLEIND',
    'SIEMENS', 'HINDALCO', 'HAL', 'DLF', 'ZOMATO', 'GAIL', 'BPCL', 'PFC', 'IRFC', 'HDFCLIFE',
    'ABB', 'TECHM', 'ADANIGREEN', 'TATACONSUM', 'BRITANNIA', 'CHOLAFIN', 'RECLTD', 'IOC', 'UNITDSPR', 'BAJAJ-AUTO',
    'DIVISLAB', 'GODREJCP', 'CIPLA', 'TATACOMM', 'JINDALSTEL', 'EICHERMOT', 'SHRIRAMFIN', 'HAVELLS', 'INDUSINDBK', 'DRREDDY',
    'APOLLOHOSP', 'HEROMOTOCO', 'TVSMOTOR', 'AWL', 'PATANJALI', 'MAXHEALTH', 'SOLARINDS', 'PIIND', 'CUMMINSIND', 'L&TFH',
    'POLYCAB', 'SRF', 'COLPAL', 'ASHOKLEY', 'DALBHARAT', 'BERGEPAINT', 'MUTHOOTFIN', 'TATAELXSI', 'AUBANK', 'YESBANK',

    # User's Request List (Mid/Small caps from image)
    'JUBLINGREA', 'MUKANDLTD', 'GMDC', 'MMTC', 'FUSION', 'SWARA', 'BBL', 'BONDADA', 'IPL', 'TVSELECT',
    'WSTCSTPAPR', 'HINDOILEXP', 'MOL', 'ANDHRAPAP', 'ENGINERSIN',

    # Additional Nifty 500 High Volume
    'RVNL', 'IRCON', 'MAZDOCK', 'COCHINSHIP', 'BHEL', 'PUNJABNATION', 'SUZLON', 'IDEA', 'GMRINFRA', 'SOUTHBANK',
    'IDFCFIRSTB', 'J&KBANK', 'MANAPPURAM', 'ABCAPITAL', 'PEL', 'L&TFH', 'L&T', 'UPL', 'PETRONET', 'FEDERALBNK'
]

def scan_round():
    """One round of scan - returns results dict"""
    buying_activity = []
    for sym in universe:
        try:
            t = yf.Ticker(sym + ".NS")
            hist = t.history(period="10d", interval="1d")
            if len(hist) < 6: continue

            last_vol = hist['Volume'].iloc[-1]
            avg_vol = hist['Volume'].iloc[-6:-1].mean()
            last_price = hist['Close'].iloc[-1]
            prev_price = hist['Close'].iloc[-2]
            price_change = ((last_price - prev_price) / prev_price) * 100

            # Criteria: Volume Surge + Price Up
            if price_change > 0:
                vol_ratio = last_vol / avg_vol
                intensity = vol_ratio * price_change
                buying_activity.append({
                    "symbol": sym,
                    "intensity": intensity,
                    "vol_surge": round(vol_ratio, 2),
                    "price_change": round(price_change, 2)
                })
        except:
            continue

    # Find Top 10 by Buying Intensity
    top_10_buying = sorted(buying_activity, key=lambda x: x['intensity'], reverse=True)[:10]

    scored_top_10 = []
    for item in top_10_buying:
        score_res = score_stock(item['symbol'])
        if score_res:
            score_res['intensity'] = item['intensity']
            score_res['vol_surge'] = item['vol_surge']
            scored_top_10.append(score_res)

    # Rank Top 10 by Score
    scored_top_10.sort(key=lambda x: x['score'], reverse=True)

    return {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "top_buying": top_10_buying,
        "top_scored": scored_top_10[:3],
        "all_scored": scored_top_10
    }

def ist_now():
    # IST = UTC+5:30
    utc_now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    return utc_now + datetime.timedelta(hours=5, minutes=30)

def market_open_wait():
    # Market open ~9:15 IST; start scanning at 9:14 so first result is available by 9:16
    now = ist_now()
    open_t = now.replace(hour=9, minute=14, second=0, microsecond=0)
    if now < open_t:
        wait = (open_t - now).total_seconds()
        time.sleep(max(wait, 1))
        return False
    return True

def main():
    print(f"Starting live buying surge scanner - {ist_now()}")
    print(f"Universe: {len(universe)} stocks")
    print("Will start scanning at 9:14 IST, refresh every 60 seconds, stop at 15:30 IST.")
    print("Press Ctrl+C to stop\n")

    try:
        while True:
            now = ist_now()
            open_t = now.replace(hour=9, minute=14, second=0, microsecond=0)
            close_t = now.replace(hour=15, minute=30, second=0, microsecond=0)
            if now < open_t or now > close_t:
                print(f"Waiting for market hours (IST)...")
                time.sleep(30)
                continue

            result = scan_round()

            # Print summary (ASCII only - no emoji/unicode to avoid cp1252 errors)
            print(f"\n{'='*60}")
            print(f"SCAN RESULTS - {result['timestamp']}")
            print(f"{'='*60}")
            print(f"Top 10 Buying Activity (Intensity):")
            for i, item in enumerate(result['top_buying'], 1):
                print(f"  {i}. {item['symbol']}: Intensity {item['intensity']:.2f} (Vol Surge: {item['vol_surge']}x, Price: +{item['price_change']}%)")

            print(f"\nTop 3 Scored Picks:")
            for i, s in enumerate(result['top_scored'], 1):
                print(f"  {i}. {s['symbol']}: Score {s['score']}/100 | Tech:{s['tech']} Mom:{s['mom']} Fund:{s['fund']} News:{s['news']} | PE:{s['pe']} RSI:{s['rsi']} | Price:{s['price']} | Change:+{s['change']}%")

            # Export JSON
            with open('buying_surge_results_live.json', 'w') as f:
                json.dump(result, f, indent=2)

            print(f"\nSaved to buying_surge_results_live.json")
            print(f"Next refresh in 60 seconds... (Ctrl+C to stop)\n")

            # Wait 60 seconds
            time.sleep(60)

    except KeyboardInterrupt:
        print("\nScanner stopped by user.")

if __name__ == "__main__":
    main()