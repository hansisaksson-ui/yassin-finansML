import yfinance as yf
import pandas as pd
import numpy as np

tickers = [
    "NVDA", "TSLA", "AAPL", "MSFT", "GOOGL", "AMZN", "META", "AMD",
    "KO", "PEP", "PG", "JNJ", "MCD", "WM", "COST", "WMT",
    "XOM", "CVX", "LLY", "UNH", "BRK-B", "V", "MA", "JPM"
]

print(f" Downloading data for {len(tickers)} stocks (Stable Method)...")

combined_data = {}

for t in tickers:
    try:
        stock = yf.Ticker(t)
        hist = stock.history(start="2022-01-01", end="2024-01-01")
        
        if not hist.empty:
            combined_data[t] = hist['Close']
            
    except Exception as e:
        print(f"Could not download {t}: {e}")

data = pd.DataFrame(combined_data)

print("Calculating Sharpe Ratio")
daily_returns = data.pct_change()
mean_returns = daily_returns.mean()
std_dev = daily_returns.std()
risk_free_rate = 0.04 

sharpe_ratios = ((mean_returns - (risk_free_rate / 252)) / std_dev) * np.sqrt(252)

sharpe_df = pd.DataFrame({'Sharpe Ratio': sharpe_ratios})
sharpe_df = sharpe_df.sort_values(by='Sharpe Ratio', ascending=False)

print("All 30 stocks by sharpe ratio")
print(sharpe_df.head(30))
