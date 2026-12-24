import yfinance as yf
import pandas as pd
import numpy as np
import json
import datetime
import time
import os
import subprocess

# EMA & RSI Calculations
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

# Scoring Logic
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
        s_tech += 15 # Breakout

        # Momentum (20) - 5 Day
        g5d = ((last - closes[-6]) / closes[-6]) * 100
        s_mom = 20 if g5d > 5 else 10 if g5d > 0 else 0

        # Fundamentals (20)
        info = t.info
        pe = info.get('trailingPE', 25)
        if pe < 20: s_fund = 20
        elif pe < 30: s_fund = 15
        elif pe < 40: s_fund = 10
        else: s_fund = 5

        # News (20)
        news_list = t.news or []
        s_news = min(20, len(news_list) * 4)
        latest_news = []
        for n in news_list[:1]:
            latest_news.append({
                "title": n.get('title', 'Market Update'),
                "source": n.get('publisher', 'NSE Feed'),
                "link": n.get('link', '#')
            })

        return {
            "symbol": sym,
            "score": s_tech + s_mom + s_fund + s_news,
            "tech": s_tech, "mom": s_mom, "fund": s_fund, "news": s_news,
            "pe": round(pe, 1), "rsi": round(rsi, 1), "price": round(last, 2), "change": round(g5d, 2),
            "news_items": latest_news
        }
    except:
        return None

# Expanded Sectors (YESBANK added to Bank)
sectors_universe = {
    "Nifty Bank": ['HDFCBANK', 'ICICIBANK', 'KOTAKBANK', 'AXISBANK', 'INDUSINDBK', 'AUBANK', 'YESBANK', 'PNB', 'BANKBARODA', 'SBIN'],
    "Nifty IT": ['TCS', 'INFY', 'HCLTECH', 'LTIM', 'TECHM', 'WIPRO', 'MPHASIS', 'COFORGE'],
    "Nifty Auto": ['MARUTI', 'M&M', 'BAJAJ-AUTO', 'EICHERMOT', 'HEROMOTOCO', 'TVSMOTOR', 'ASHOKLEY', 'TATAMOTORS'],
    "Nifty Pharma": ['SUNPHARMA', 'DRREDDY', 'CIPLA', 'DIVISLAB', 'APOLLOHOSP', 'LUPIN', 'MANKIND'],
    "Nifty Metal": ['TATASTEEL', 'JSWSTEEL', 'HINDALCO', 'VEDL', 'NMDC', 'JINDALSTEL', 'COALINDIA'],
    "Nifty FMCG": ['ITC', 'HINDUNILVR', 'NESTLEIND', 'BRITANNIA', 'DABUR', 'MARICO', 'TATACONSUM', 'COLPAL'],
    "Nifty Energy": ['RELIANCE', 'ONGC', 'BPCL', 'IOC', 'NTPC', 'POWERGRID', 'ADANIGREEN', 'TATAPOWER'],
    "Nifty Midcap 100": ['JUBLINGREA', 'MUKANDLTD', 'GMDC', 'MMTC', 'BBL', 'BONDADA', 'IPL', 'TVSELECT', 'ENGINERSIN', 'RVNL']
}

def scan_sectors():
    sector_results = {}
    for sector_name, syms in sectors_universe.items():
        buying_activity = []
        for sym in syms:
            try:
                t = yf.Ticker(sym + ".NS")
                hist = t.history(period="10d", interval="1d")
                if len(hist) < 6: continue
                last_vol = hist['Volume'].iloc[-1]
                avg_vol = hist['Volume'].iloc[-6:-1].mean()
                price_today = hist['Close'].iloc[-1]
                price_prev = hist['Close'].iloc[-2]
                price_change_today = ((price_today - price_prev) / price_prev) * 100

                if price_change_today > 0:
                    vol_ratio = last_vol / avg_vol
                    intensity = vol_ratio * price_change_today
                    buying_activity.append({"symbol": sym, "intensity": intensity, "vol_surge": round(vol_ratio, 2), "today": round(price_change_today, 2)})
            except: continue

        top_buying = sorted(buying_activity, key=lambda x: x['intensity'], reverse=True)[:5]
        scored_stocks = []
        for item in top_buying:
            res = score_stock(item['symbol'])
            if res:
                res['intensity'] = item['intensity']
                res['vol_surge'] = item['vol_surge']
                res['today_change'] = item['today']
                scored_stocks.append(res)
        scored_stocks.sort(key=lambda x: x['score'], reverse=True)
        sector_results[sector_name] = scored_stocks[:3]
    return {"timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "sectors": sector_results}

def git_push_json():
    try:
        subprocess.run(["git", "add", "buying_surge_results_live.json"], check=True)
        subprocess.run(["git", "commit", "-m", "Auto-update live scan"], check=True)
        subprocess.run(["git", "push"], check=True)
        print("GitHub updated.")
    except: print("Git push failed.")

if __name__ == "__main__":
    while True:
        print(f"Scan starting at {datetime.datetime.now()}...")
        data = scan_sectors()
        with open('buying_surge_results_live.json', 'w') as f:
            json.dump(data, f, indent=2)
        git_push_json()
        print("Refresh complete. Waiting 60s...")
        time.sleep(60)
