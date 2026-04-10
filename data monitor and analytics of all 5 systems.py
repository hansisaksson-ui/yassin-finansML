import alpaca_trade_api as tradeapi
import time
import os

BASE_URL = "https://paper-api.alpaca.markets"
STARTING_BALANCE = 100000.0 

ACCOUNTS = [
    {
        "name": "SE Day Trader (SPOT)",
        "key": "PKJHTSXTNFC4ZECWENKZASR7MU",
        "secret": "2U8yMSnNPq9e26DJLkP83fRtxLqc8gj3TVTweCttLU78"
    },
    {
        "name": "SE Long Term (CAPM)",
        "key": "PKYKOKTUHKNHJJC4KJNOI6L7UR",
        "secret": "J3DndtVDF9ANhUxz7LCvFK3CcqncxRGRg8ttnyVVTsop"
    },
    {
        "name": "US Day Trader (TSLA)",
        "key": "PKVVGJ7CT4HU4TEZTDDZWRVPA4",
        "secret": "E31kJPnXQid241CLk3Sq87ZAa6kQE4DywmJuicHauaq9"
    },
    {
        "name": "US Long Term (CAPM)",
        "key": "PKDZXSO5MU5RWZ7EAXFYFZV42T",
        "secret": "39ouKjPiK8MNZ49oVVR3jhRTwyfEEezszficuqAX6xit"
    },
    {
        "name": "Swing Trader (TSLA)",
        "key": "PKXDYZ724TFODL3HJHO52WBV3D",
        "secret": "DhWs4NcD3c9wmEPjBiL4XZidMwXQ97MRqsYQxvunys48"
    }
]

def print_dashboard():
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("\n" + "="*105)
    print(f" 📊  MASTER TRADING CENTER (ALL TIME PERFORMANCE)")
    print("="*105)
    
    print(f"{'STRATEGY NAME':<22} | {'EQUITY':<12} | {'DAY P/L':<12} | {'ALL TIME P/L':<15} | {'STATUS'}")
    print("-" * 105)

    total_equity = 0
    total_day_pl = 0
    total_all_time_pl = 0

    for acc in ACCOUNTS:
        try:
            api = tradeapi.REST(acc['key'], acc['secret'], BASE_URL, api_version='v2')
            account = api.get_account()
            
            equity = float(account.equity)
            last_equity = float(account.last_equity)
            
            day_pl_dollars = equity - last_equity
            all_time_pl = equity - STARTING_BALANCE
            
            total_equity += equity
            total_day_pl += day_pl_dollars
            total_all_time_pl += all_time_pl

            positions = api.list_positions()
            holding_str = "CASH"
            
            if len(positions) > 0:
                unrealized = 0.0
                for p in positions:
                    unrealized += float(p.unrealized_pl)
                
                p_symbol = positions[0].symbol
                
                holding_str = f"HOLDING {p_symbol}"
                if len(positions) > 1:
                    holding_str += f" +{len(positions)-1}"
                holding_str += f" (${unrealized:+.2f})"

            print(f"{acc['name']:<22} | ${equity:<11.2f} | ${day_pl_dollars:<+11.2f} | ${all_time_pl:<+14.2f} | {holding_str}")

        except Exception as e:
            print(f"{acc['name']:<22} | ⚠️ CONNECTION ERROR")

    print("-" * 105)
    
    print(f"{'TOTAL NET WORTH':<22} | ${total_equity:<11.2f} | ${total_day_pl:<+11.2f} | ${total_all_time_pl:<+14.2f}")
    print("="*105)
    print("Updates every minute. (Press Ctrl+C to stop)")

if __name__ == "__main__":
    while True:
        try:
            print_dashboard()
            time.sleep(60)
        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception as e:
            print(f"Critical Dashboard Error: {e}")
            time.sleep(10)