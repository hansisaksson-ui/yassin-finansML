import yfinance as yf
import matplotlib.pyplot as plt

ticker = "NVDA"

data = yf.download(ticker, period="3y", progress=False)

data['SMA_50'] = data['Close'].rolling(window=50).mean()

data['SMA_200'] = data['Close'].rolling(window=200).mean()


plt.figure(figsize=(12, 6))
plt.title(f"{ticker} Support and Resistance technical analysis")

plt.plot(data.index, data['Close'], label='Price', color='black', alpha=0.5)

plt.plot(data.index, data ['SMA_50'], label='Fas Line Moving Average', color='blue', linestyle='--')

plt.plot(data.index, data ['SMA_200'], label='Slow Line Moving Average', color='red', linestyle='--')


plt.legend()
plt.grid(True)
plt.show()

latest = data.iloc[-1]

print(f"Analysis for {ticker}")
print(f"Current Price: ${latest['Close'].item():.2f}")
