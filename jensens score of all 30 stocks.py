import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

RISK_FREE_RATE = 0.04
MARKET_TICKER = "^GSPC"
# ---------------------

print("1. Getting data for 30 stocks + S&P 500...")
tickers = [
    "AAPL", "NVDA", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "BRK-B", "TSM", "LLY", 
    "AVGO", "V", "JPM", "WMT", "XOM", "UNH", "MA", "PG", "COST", "JNJ", 
    "HD", "MRK", "ABBV", "BAC", "NFLX", "AMD", "KO", "PEP", "CVX", "ORCL"
]

all_tickers = tickers + [MARKET_TICKER]
data = yf.download(all_tickers, period="5y", group_by="ticker", progress=False)

try:
    prices = data.xs('Close', level=1, axis=1)
except:
    prices = data['Close']

print("\n2. Calculating Jensen's Alpha & Metrics...")

monthly_returns = prices.resample('M').last().pct_change().dropna()

market_returns = monthly_returns[MARKET_TICKER]
market_annual_return = market_returns.mean() * 12

results = []

for ticker in tickers:
    if ticker not in monthly_returns.columns:
        continue

    stock_returns = monthly_returns[ticker]
    
    covariance = stock_returns.cov(market_returns)
    variance = market_returns.var()
    beta = covariance / variance
    
    actual_return = stock_returns.mean() * 12
    
    expected_return = RISK_FREE_RATE + beta * (market_annual_return - RISK_FREE_RATE)
    
    alpha = actual_return - expected_return
    
    results.append({
        "Ticker": ticker,
        "Beta": round(beta, 2),
        "Actual_Return": round(actual_return * 100, 2),
        "Expected_Return_CAPM": round(expected_return * 100, 2),
        "Alpha": round(alpha * 100, 2) # Converted to % for display
    })

df = pd.DataFrame(results)
df.set_index("Ticker", inplace=True)

df_sorted = df.sort_values(by="Alpha", ascending=False)

print("\n" + "="*50)
print("TOP 6 STOCKS (By Jensen's Alpha)")
print("="*50)
print(df_sorted.head(6)[['Alpha', 'Beta', 'Actual_Return']])

print("\n" + "="*50)
print("Full List Sorted by Alpha")
print(df_sorted)