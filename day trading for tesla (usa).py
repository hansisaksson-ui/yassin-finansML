import alpaca_trade_api as tradeapi
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import yfinance as yf
import pandas as pd
import time
from datetime import datetime

API_KEY = "PKVVGJ7CT4HU4TEZTDDZWRVPA4"
SECRET_KEY = "E31kJPnXQid241CLk3Sq87ZAa6kQE4DywmJuicHauaq9"
BASE_URL = "https://paper-api.alpaca.markets"

SYMBOL = 'TSLA'
SMA_FAST = 10
SMA_SLOW = 30

api = tradeapi.REST(API_KEY, SECRET_KEY, BASE_URL, api_version='v2')

def get_signal():
    print(f"🔍 Checking charts for {SYMBOL}...")
    
    data = yf.download(SYMBOL, period="5d", interval="5m", progress=False)
    
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    
    if len(data) < SMA_SLOW:
        return None

    data['SMA_Fast'] = data['Close'].rolling(window=SMA_FAST).mean()
    data['SMA_Slow'] = data['Close'].rolling(window=SMA_SLOW).mean()

    last_row = data.iloc[-1]
    prev_row = data.iloc[-2]

    if prev_row['SMA_Fast'] < prev_row['SMA_Slow'] and last_row['SMA_Fast'] > last_row['SMA_Slow']:
        return "BUY"
    
    elif prev_row['SMA_Fast'] > prev_row['SMA_Slow'] and last_row['SMA_Fast'] < last_row['SMA_Slow']:
        return "SELL"
    else:
        return "HOLD"

def get_sentiment(ticker):
    print(f"🗞️ Reading news for {ticker}...")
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

def run_day_trader():
    print(f"\n⚡ DAY TRADER STARTED for {SYMBOL}")
    
    while True:
        try:
            clock = api.get_clock()
            if not clock.is_open:
                print("zzz Market is Closed. Waiting...")
                time.sleep(60)
                continue

            signal = get_signal()
            current_price = float(api.get_latest_trade(SYMBOL).price)

            if signal == "BUY":
                print(f"🚦 Math says BUY. Checking News...")
                sentiment = get_sentiment(SYMBOL)
                
                if sentiment == "NEGATIVE":
                    print(f"🛑 BLOCKED: Math said Buy, but News is NEGATIVE (Risk of crash).")
                else:
                    account = api.get_account()
                    equity = float(account.equity)
                    
                    if sentiment == "POSITIVE":
                        allocation_pct = 0.20
                        print(f"🔥 News is POSITIVE! Allocating 20% of portfolio.")
                    else:
                        allocation_pct = 0.10
                        print(f"😐 News is Neutral. Allocating 10% of portfolio.")
                    
                    target_amount = equity * allocation_pct
                    print(f"💰 Target Allocation: ${target_amount:.2f}")

                    qty_to_buy = int(target_amount // current_price)
                    
                    if qty_to_buy > 0:
                        api.submit_order(symbol=SYMBOL, qty=qty_to_buy, side='buy', type='market', time_in_force='day')
                        print(f"🚀 BOUGHT {qty_to_buy} shares at ${current_price:.2f}")
                    else:
                        print(f"💸 Not enough cash for 1 share.")
            
            elif signal == "SELL":
                try:
                    position = api.get_position(SYMBOL)
                    qty_owned = position.qty
                    
                    if int(qty_owned) > 0:
                        print(f"🔴 SELL SIGNAL! Price: ${current_price}")
                        api.submit_order(symbol=SYMBOL, qty=qty_owned, side='sell', type='market', time_in_force='gtc')
                        print(f"   -> Sold {qty_owned} shares.")
                    else:
                        print("🔴 Sell Signal, but we don't own any shares yet.")
                except:
                    print("🔴 Sell Signal, but we have 0 position.")
            
            else:
                print(f"Stocks flat. Waiting... (Price: ${current_price})")

            print("⏳ Waiting 60 seconds for next candle...")
            time.sleep(60)

        except Exception as e:
            print(f"⚠️ Error: {e}")
            time.sleep(10)

run_day_trader()