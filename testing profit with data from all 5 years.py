import yfinance as yf
import pandas as pd
import numpy as np

START_DATE = "2021-01-01"
END_DATE   = "2025-12-31" 
tickers = ["NVDA", "AVGO", "LLY", "XOM", "WMT", "GOOGL"]
BUDGET = 10000

trained_weights = np.array([0.194, 0.176, 0.189, 0.158, 0.152, 0.131]) 

print(f"1. Testing all 5 years strategy on {START_DATE} to {END_DATE}")
data = yf.download(tickers, start=START_DATE, end=END_DATE, group_by="ticker", progress=False)

try:
    prices = data.xs('Close', level=1, axis=1)
except:
    prices = data['Close']

prices = prices[tickers]

stock_growth = prices.pct_change().dropna()
stock_cumulative_return = (1 + stock_growth).cumprod()

portfolio_value_over_time = (stock_cumulative_return * trained_weights * BUDGET).sum(axis=1)

final_value = portfolio_value_over_time.iloc[-1]
profit = final_value - BUDGET

print(f"Starting Investment:  ${BUDGET:,.2f}")
print(f"Total Profit:         ${profit:,.2f}")

print("\nIndividual Stock Performance in this period:")
final_stock_values = stock_cumulative_return.iloc[-1]
for i, ticker in enumerate(tickers):
    stock_money = final_stock_values[ticker] * trained_weights[i] * BUDGET
    print(f"{ticker:<10} turned into: ${stock_money:,.2f}")