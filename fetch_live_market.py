import json
import requests
import yfinance as yf
import numpy as np

# Load Kotak session
with open(r'D:\app-trade\india-day-trader-skill\kotak_session.json', 'r') as f:
    session = json.load(f)

access_token = session['access_token']
trade_sid = session['trade_sid']
base_url = session['base_url']

print("Loaded Kotak Session successfully. Fetching live market data...")

# Let's test Kotak quote API or fall back to robust yfinance live snapshot for broader market
def get_live_data(symbols):
    results = []
    for sym in symbols:
        try:
            t = yf.Ticker(sym + ".NS")
            hist = t.history(period="5d", interval="1d", auto_adjust=False)
            if len(hist) >= 2:
                last = hist['Close'].iloc[-1]
                prev = hist['Close'].iloc[-2]
                pct = ((last - prev) / prev) * 100
                vol = hist['Volume'].iloc[-1]
                results.append({
                    "symbol": sym,
                    "price": round(float(last), 2),
                    "change": round(float(pct), 2),
                    "volume": int(vol)
                })
        except Exception as e:
            pass
    return results

# Sample broad market stocks
universe = ['HDFCBANK', 'RELIANCE', 'AXISBANK', 'M&M', 'TVSMOTOR', 'HEROMOTOCO', 'BAJAJFINSV', 'SBIN', 'ICICIBANK', 'INFY', 'TCS', 'ITC', 'LT', 'SUNPHARMA', 'WIPRO']
data = get_live_data(universe)

# Sort by change %
data.sort(key=lambda x: x['change'], reverse=True)

print("\nTOP BULLISH (LONG BUILD-UP):")
for d in data[:4]:
    print(f"  {d['symbol']}: +{d['change']}% (Price: {d['price']}, Vol: {d['volume']:,})")

print("\nTOP BEARISH (SHORT BUILD-UP):")
for d in data[-4:]:
    print(f"  {d['symbol']}: {d['change']}% (Price: {d['price']}, Vol: {d['volume']:,})")
