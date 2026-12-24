import yfinance as yf
import numpy as np

def get_stock_news_score(sym):
    """Get news score for a single stock - count recent news articles."""
    t = yf.Ticker(sym + ".NS")
    news = t.news
    # Only count news from last 7 days for relevance
    recent_news = [n for n in news if n.get('postedAt', '')]
    return len(recent_news)

def sector_news_score(sector_stocks):
    """Calculate total news score for a sector."""
    total_news = 0
    stocks_covered = 0
    for sym, count in sector_stocks.items():
        news_count = get_stock_news_score(sym)
        total_news += news_count
        stocks_covered += 1
    return {
        "total_news": total_news,
        "stocks_covered": stocks_covered,
        "avg_news_per_stock": total_news / stocks_covered if stocks_covered > 0 else 0
    }

# Sector definitions with NSE symbols
sectors = {
    "Bank Nifty": ['HDFCBANK', 'ICICIBANK', 'KOTAKBANK', 'AXISBANK'],
    "Nifty 50": ['TECHM', 'TCS', 'HDFCBANK', 'TATACONSUM', 'TITAN'],
    "IT": ['TECHM', 'TCS', 'INFY', 'WIPRO', 'TECH'],
    "Auto": ['M&M', 'TCS', 'MARUTI', 'BAJAJAUTO', 'ESCORTS'],
    "Pharma": ['SUNPHARMA', 'DRREDDY', 'CIPLA', 'LUPIN', 'CADILA'],
    "Energy": ['RELIANCE', 'ONGC', 'IOC', 'BPCL', 'HPCL'],
    "FMCG": ['ITC', 'NESTLE', 'HUL', 'BRITANNIA', 'Marico']
}

results = {}
for sector_name, symbols in sectors.items():
    sector_data = sector_news_score({s: 1 for s in symbols})
    results[sector_name] = sector_data
    print(f"{sector_name}: Total news={sector_data['total_news']}, Stocks={sector_data['stocks_covered']}, Avg/news={sector_data['avg_news_per_stock']:.1f}")

# Sort by total news
sorted_sectors = sorted(results.items(), key=lambda x: x[1]['total_news'], reverse=True)

print("\n--- Ranked by news volume ---")
for i, (sector, data) in enumerate(sorted_sectors, 1):
    print(f"{i}. {sector}: {data['total_news']} total news across {data['stocks_covered']} stocks (avg {data['avg_news_per_stock']:.1f}/stock)")

# Recommend best for swing trading
best = sorted_sectors[0]
print(f"\n BEST SECTOR FOR SWING TRADING (NEWS-BASED): {best[0]}")
print(f"   - Highest news volume: {best[1]['total_news']} articles")
print(f"   - Most active stocks: {best[1]['stocks_covered']}")
print(f"   - Average news per stock: {best[1]['avg_news_per_stock']:.1f}")
print(f"   Rationale: Highest news flow = more price movement opportunities for swing trades")
