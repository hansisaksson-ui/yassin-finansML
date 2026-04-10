import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


print("1. Getting data for the 30 stocks")
tickers = [
    "AAPL", "NVDA", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "BRK-B", "TSM", "LLY", 
    "AVGO", "V", "JPM", "WMT", "XOM", "UNH", "MA", "PG", "COST", "JNJ", 
    "HD", "MRK", "ABBV", "BAC", "NFLX", "AMD", "KO", "PEP", "CVX", "ORCL"
]

data = yf.download(tickers, period="5y", group_by="ticker", progress=False)

try:
    prices = data.xs('Close', level=1, axis=1)
except:
    prices = data['Close']

print("\n2. Calculating Risk and Return for every stock")

daily_returns = prices.pct_change().dropna()

results = []
for ticker in tickers:
    stock_returns = daily_returns[ticker]
    
    avg_return = stock_returns.mean() * 252
    std_dev = stock_returns.std() * np.sqrt(252)
    
    expected_return_pct = round(avg_return * 100, 2)
    risk_pct = round(std_dev * 100, 2)
    
    results.append({
        "Ticker": ticker,
        "Expected_Return": expected_return_pct,
        "Risk_Volatility": risk_pct
    })
df_results = pd.DataFrame(results)

df_results.set_index("Ticker", inplace=True)

df_results.to_csv("capm_risk_return_data.csv")

print("\nDone! Calculated Risk and Return for all 30 stocks.")
print(df_results)

print("\n3. Now nerating Graph")

plt.figure(figsize=(14, 8))

plt.scatter(df_results['Risk_Volatility'], df_results['Expected_Return'], color='blue', s=50)


for ticker in df_results.index:
    x = df_results.loc[ticker, 'Risk_Volatility']
    y = df_results.loc[ticker, 'Expected_Return']
    
    plt.text(x + 0.5, y - 0.5, ticker, fontsize=15)
x
plt.title('Risk vs. Return: The 30 Stocks', fontsize=16)
plt.xlabel('Annualized Risk %')
plt.ylabel('Annualized Expected Return %')
plt.grid(True, linestyle='--', alpha=0.5)

plt.axhline(df_results['Expected_Return'].mean(), color='red', linestyle='--', alpha=0.3, label='Average Return')
plt.axvline(df_results['Risk_Volatility'].mean(), color='red', linestyle='--', alpha=0.3, label='Average Risk')