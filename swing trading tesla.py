import alpaca_trade_api as tradeapi
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import yfinance as yf
import pandas as pd
import time
from datetime import datetime

API_KEY = "PKXDYZ724TFODL3HJHO52WBV3D"
SECRET_KEY = "DhWs4NcD3c9wmEPjBiL4XZidMwXQ97MRqsYQxvunys48"
BASE_URL = "https://paper-api.alpaca.markets"

SYMBOL = 'TSLA'
SMA_FAST = 20
SMA_SLOW = 50

api = tradeapi.REST(API_KEY, SECRET_KEY, BASE_URL, api_version='v2')

def get_signal():
    print(f" SWING: Checking 1-Hour charts for {SYMBOL}...")
    
    data = yf.download(SYMBOL, period="1y", interval="1h", progress=False)
    
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    if len(data) < SMA_SLOW:
        print("⚠️ Not enough data yet.")
        return None

    data['SMA_Fast'] = data['Close'].rolling(window=SMA_FAST).mean()
    data['SMA_Slow'] = data['Close'].rolling(window=SMA_SLOW).mean()

    last_row = data.iloc[-2] 
    prev_row = data.iloc[-3]

    if prev_row['SMA_Fast'] < prev_row['SMA_Slow'] and last_row['SMA_Fast'] > last_row['SMA_Slow']:
        return "BUY"
    
    elif prev_row['SMA_Fast'] > prev_row['SMA_Slow'] and last_row['SMA_Fast'] < last_row['SMA_Slow']:
        return "SELL"
    
    else:
        print(f"   Using 1-Hour Candles | Fast: {last_row['SMA_Fast']:.2f} | Slow: {last_row['SMA_Slow']:.2f}")
        return "HOLD"

def get_sentiment(ticker):
    print(f" Reading news for {ticker}...")
    try:
        nltk.download('vader_lexicon', quiet=True)
        news = api.get_news(symbol=ticker, limit=3)
        analyzer = SentimentIntensityAnalyzer()
        score = 0
        for n in news:
            sentiment = analyzer.polarity_scores(n.headline)
            score += sentiment['compound']
        
        if score <= -0.5: return "NEGATIVE"
        elif score >= 0.5: return "POSITIVE"
        else: return "NEUTRAL"
    except:
        return "NEUTRAL"

def run_swing_trader():
    print(f"\n TESLA SWING TRADER STARTED (Checking every 60 mins)")
    while True:
        try:
            clock = api.get_clock()
            if not clock.is_open:
                print("zzz Market Closed. Sleeping for 1 hour...")
                time.sleep(3600)
                continue

            signal = get_signal()
            current_price = float(api.get_latest_trade(SYMBOL).price)

            if signal == "BUY":
                print(f"🚦 Math says BUY. Checking News...")
                sentiment = get_sentiment(SYMBOL)
                
                if sentiment == "NEGATIVE":
                    print(f"🛑 BLOCKED: Math said Buy, but News is NEGATIVE (Risk of crash).")
                else:
                    print(f"✅ Green Light! News is {sentiment}. Executing Buy.")
                    
                    target_amount = 10000 
                    qty_to_buy = int(target_amount // current_price)
                    
                    if qty_to_buy > 0:
                        api.submit_order(symbol=SYMBOL, qty=qty_to_buy, side='buy', type='market', time_in_force='gtc')
                        print(f"🚀 BOUGHT {qty_to_buy} shares at ${current_price:.2f}")
                    else:
                        print(f"💰 Not enough cash for 1 share.")

            elif signal == "SELL":
                try:
                    position = api.get_position(SYMBOL)
                    qty_owned = int(position.qty)
                    
                    if qty_owned > 0:
                        print(f"🔴 SELL SIGNAL! Price: ${current_price}")
                        api.submit_order(symbol=SYMBOL, qty=qty_owned, side='sell', type='market', time_in_force='day')
                        print(f"   -> Sold all {qty_owned} shares.")
                    else:
                        print("🔴 Sell Signal, but we don't own any shares.")
                except:
                     print("🔴 Sell Signal, but we hold 0 position.")

            else:
                print(f"   No trend change. Holding... (Price: ${current_price})")

            print("⏳ Waiting 60 minutes for next candle...")
            time.sleep(3600) 

        except Exception as e:
            print(f"⚠️ Error: {e}")
            time.sleep(60)

run_swing_trader()