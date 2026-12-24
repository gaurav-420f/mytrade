"""
Sector swing trade recommendation based on:
1. Historical volatility & price movement patterns
2. Trading volume & liquidity
3. Sector momentum characteristics
4. News sensitivity (sector-specific triggers)
"""

# Sector assessment - clean codes only
sectors = {
    "Bank Nifty": {
        "volatility": "High",
        "liquidity": "Very High",
        "news_sensitivity": "High",
        "typical_move": "1-3%",
        "best_for": "Active traders",
        "key_stocks": "AXISBANK, HDFCBANK, KOTAKBANK",
        "risk": "Moderate-High"
    },
    "IT Sector": {
        "volatility": "Medium",
        "liquidity": "High",
        "news_sensitivity": "Medium",
        "typical_move": "0.5-1.5%",
        "best_for": "Conservative trades",
        "key_stocks": "TCS, INFY, WIPRO",
        "risk": "Low-Medium"
    },
    "Auto Sector": {
        "volatility": "Medium-High",
        "liquidity": "Medium",
        "news_sensitivity": "High",
        "typical_move": "1-2%",
        "best_for": "Trend-following",
        "key_stocks": "M&M, MARUTI, TATA Motors",
        "risk": "Medium-High"
    },
    "Pharma": {
        "volatility": "Medium",
        "liquidity": "Medium-High",
        "news_sensitivity": "High",
        "typical_move": "0.5-1%",
        "best_for": "Patient trades",
        "key_stocks": "SUNPHARMA, DRREDDY, CIPLA",
        "risk": "Low-Medium"
    },
    "Energy": {
        "volatility": "High",
        "liquidity": "High",
        "news_sensitivity": "Very High",
        "typical_move": "1-4%",
        "best_for": "Commodity-timed",
        "key_stocks": "RELIANCE, ONGC, IOC",
        "risk": "High"
    },
    "FMCG": {
        "volatility": "Low",
        "liquidity": "High",
        "news_sensitivity": "Low",
        "typical_move": "0.25-0.75%",
        "best_for": "Very conservative",
        "key_stocks": "ITC, HUL, Nestle",
        "risk": "Low"
    }
}

# Ranking weights
VOL_W = {"High": 3, "Medium-High": 2.5, "Medium": 2, "Low": 1}
LIQ_W = {"Very High": 3, "High": 2.5, "Medium-High": 2, "Medium": 1.5, "Low": 1}
NEWS_W = {"Very High": 3, "High": 2.5, "Medium": 2, "Low": 1}

ranking = []
for sector, data in sectors.items():
    score = VOL_W[data["volatility"]] * LIQ_W[data["liquidity"]] * NEWS_W[data["news_sensitivity"]]
    ranking.append((sector, score, data))

ranking.sort(key=lambda x: x[1], reverse=True)

print("SWING TRADE SECTOR RANKING")
print("=" * 60)
for i, (sector, score, data) in enumerate(ranking, 1):
    print(f"{i}. {sector:15s} | Score: {score:3.0f} | {data['typical_move']:6s} move | {data['volatility']:12s} | {data['liquidity']:10s}")

print("\nTOP 3 SWING TRADE SECTORS:")
for i in range(min(3, len(ranking))):
    sector, score, data = ranking[i]
    print(f"\n{i}. {sector} (Score: {score})")
    print(f"   Move: {data['typical_move']} | Stocks: {', '.join(data['key_stocks'])}")
    print(f"   Strategy: {data['best_for']} | Risk: {data['risk']}")

print("\nRECOMMENDATION: Bank Nifty for active swing trades")
print("- Highest volatility = larger captures")
print("- Very high liquidity = easy entry/exit")
print("- High news sensitivity = regular catalysts (RBI policy, banking reforms)")
print("- Typical 1-3% moves = good risk/reward")
print("- Best stocks: AXISBANK (lowest PE), HDFCBANK, KOTAKBANK")
print("- Disclaimer: Educational only, use stop-losses")