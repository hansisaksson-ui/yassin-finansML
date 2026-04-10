import alpaca_trade_api as tradeapi
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import yfinance as yf
import pandas as pd
import time
from datetime import datetime, timezone

API_KEY = "PKDZXSO5MU5RWZ7EAXFYFZV42T"
SECRET_KEY = "39ouKjPiK8MNZ49oVVR3jhRTwyfEEezszficuqAX6xit"
BASE_URL = "https://paper-api.alpaca.markets"

WATCHLIST = ['NVDA', 'AVGO', 'LLY', 'WMT', 'XOM', 'GOOGL']

api = tradeapi.REST(API_KEY, SECRET_KEY, BASE_URL, api_version='v2')

def get_beta_and_return(ticker):
    """Calculates Expected Return using CAPM"""
    try:
        data = yf.download([ticker, '^GSPC'], period="2y", interval="1wk", progress=False)['Close']
        
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)
            
        returns = data.pct_change().dropna()
        if len(returns) < 10: return 0.0

        cov = returns[ticker].cov(returns['^GSPC'])
        var = returns['^GSPC'].var()
        beta = cov / var
        
        risk_free = 0.045
        market_ret = 0.10
        expected_return = risk_free + beta * (market_ret - risk_free)
        
        return max(0, expected_return)
    except:
        return 0.0

def get_sentiment_score(ticker):
    """Returns a multiplier: 1.2 for Good News, 0.5 for Bad News"""
    try:
        nltk.download('vader_lexicon', quiet=True)
        news = api.get_news(symbol=ticker, limit=3)
        analyzer = SentimentIntensityAnalyzer()
        score = 0
        for n in news:
            s = analyzer.polarity_scores(n.headline)
            score += s['compound']
        
        if score > 0.5: return 1.2
        elif score < -0.5: return 0.0
        else: return 1.0
    except:
        return 1.0

def rebalance_portfolio():
    print(f"\n🇺🇸 STARTING US PORTFOLIO REBALANCE at {datetime.now().strftime('%H:%M')}...")
    
    scores = {}
    total_score = 0.0
    
    print("📊 Calculating Stock Quality...")
    for stock in WATCHLIST:
        exp_return = get_beta_and_return(stock)
        sentiment_mult = get_sentiment_score(stock)
        
        final_score = exp_return * sentiment_mult
        
        if final_score > 0:
            scores[stock] = final_score
            total_score += final_score
            print(f"   -> {stock}: Score {final_score:.4f} (Return {exp_return:.1%} x News {sentiment_mult})")
        else:
            print(f"   -> {stock}: Score 0.0000 (Avoid/Sell)")
            scores[stock] = 0.0

    if total_score == 0:
        print("⚠️ No good stocks found. Cash is king.")
        return

    targets = {}
    print("\n🎯 Target Allocations:")
    for stock, score in scores.items():
        weight = score / total_score
        targets[stock] = weight
        print(f"   -> {stock}: {weight*100:.1f}% of portfolio")

    account = api.get_account()
    equity = float(account.equity)
    print(f"💰 Total Portfolio Value: ${equity:.2f}")

    for stock, target_pct in targets.items():
        target_equity = equity * target_pct
        
        try:
            position = api.get_position(stock)
            current_equity = float(position.market_value)
        except:
            current_equity = 0.0

        if current_equity > target_equity + (equity * 0.02):
            diff_value = current_equity - target_equity
            current_price = float(api.get_latest_trade(stock).price)
            qty_to_sell = int(diff_value / current_price)
            
            if qty_to_sell > 0:
                print(f"📉 OVERWEIGHT: Selling {qty_to_sell} {stock} (${diff_value:.2f}) to rebalance.")
                api.submit_order(symbol=stock, qty=qty_to_sell, side='sell', type='market', time_in_force='day')

    time.sleep(5)

    for stock, target_pct in targets.items():
        target_equity = equity * target_pct
        
        try:
            position = api.get_position(stock)
            current_equity = float(position.market_value)
        except:
            current_equity = 0.0

        if current_equity < target_equity - (equity * 0.02):
            diff_value = target_equity - current_equity
            
            account = api.get_account() 
            cash = float(account.buying_power)
            
            if cash < diff_value:
                diff_value = cash * 0.95 
            
            try:
                current_price = float(api.get_latest_trade(stock).price)
                qty_to_buy = int(diff_value / current_price)
                
                if qty_to_buy > 0:
                    print(f"🚀 UNDERWEIGHT: Buying {qty_to_buy} {stock} (${diff_value:.2f}) to hit target.")
                    api.submit_order(symbol=stock, qty=qty_to_buy, side='buy', type='market', time_in_force='day')
            except Exception as e:
                print(f"⚠️ Error buying {stock}: {e}")

    print("✅ Rebalance Complete.")

print("🤖 US CAPM ROBOT ACTIVATED. Press Ctrl+C to stop.")
while True:
    try:
        clock = api.get_clock()
        if clock.is_open:
            rebalance_portfolio()
            print("💤 Portfolio Optimized. Sleeping for 1 hour...")
            time.sleep(3600)
        else:
            now_utc = datetime.now(timezone.utc)
            opening_time = clock.next_open
            wait_seconds = (opening_time - now_utc).total_seconds()
            hours = int(wait_seconds // 3600)
            minutes = int((wait_seconds % 3600) // 60)
            
            print(f"❌ Market CLOSED. Opens in {hours}h {minutes}m.")
            print("💤 Sleeping for 1 hour...")
            time.sleep(3600)
    except Exception as e:
        print(f"⚠️ Error: {e}")
        time.sleep(60)