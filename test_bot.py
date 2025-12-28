"""
Test script for the trading bot
Tests strategies with mock data or real API calls (without placing orders)
"""
import ccxt
import pandas as pd
from dotenv import load_dotenv
import os

from config import SYMBOL, TIMEFRAME
from strategies import RsiStrategy, BollingerBandStrategy, TrendFollowingStrategy

load_dotenv()


def test_strategy_with_real_data(strategy, symbol=SYMBOL, timeframe=TIMEFRAME, limit=200):
    """
    Test a strategy with real market data from Binance (no API keys needed for public data)
    
    Args:
        strategy: Strategy instance to test
        symbol: Trading pair
        timeframe: Timeframe for data
        limit: Number of candles to fetch
    """
    print(f"\n{'='*60}")
    print(f"Testing Strategy: {strategy.name}")
    print(f"Symbol: {symbol} | Timeframe: {timeframe}")
    print(f"{'='*60}\n")
    
    try:
        # Initialize exchange (public data, no API keys needed)
        exchange = ccxt.binance({
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',
            }
        })
        
        # Fetch OHLCV data
        print("Fetching market data...")
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        print(f"✓ Fetched {len(df)} candles")
        print(f"Date range: {df['timestamp'].iloc[0]} to {df['timestamp'].iloc[-1]}")
        print(f"Latest price: ${df['close'].iloc[-1]:.2f}\n")
        
        # Test strategy
        print("Calculating signals...")
        signal = strategy.calculate_signals(df)
        
        print(f"\n{'='*60}")
        print(f"RESULT: Signal = {signal.upper()}")
        print(f"{'='*60}\n")
        
        # Show some data insights
        if hasattr(strategy, 'rsi_period'):
            # RSI strategy - show RSI value
            import pandas_ta as ta
            rsi = ta.rsi(df['close'], length=strategy.rsi_period)
            print(f"Latest RSI: {rsi.iloc[-1]:.2f}")
        
        elif hasattr(strategy, 'period') and 'Bollinger' in strategy.name:
            # Bollinger Bands strategy
            import pandas_ta as ta
            bbands = ta.bbands(df['close'], length=strategy.period, std=strategy.std_dev)
            upper_cols = [col for col in bbands.columns if 'BBU' in str(col)]
            lower_cols = [col for col in bbands.columns if 'BBL' in str(col)]
            if upper_cols and lower_cols:
                latest_upper = bbands[upper_cols[0]].iloc[-1]
                latest_lower = bbands[lower_cols[0]].iloc[-1]
                print(f"Upper Band: ${latest_upper:.2f}")
                print(f"Lower Band: ${latest_lower:.2f}")
                print(f"Current Price: ${df['close'].iloc[-1]:.2f}")
        
        elif hasattr(strategy, 'fast_period'):
            # EMA Trend strategy
            import pandas_ta as ta
            ema_fast = ta.ema(df['close'], length=strategy.fast_period)
            ema_slow = ta.ema(df['close'], length=strategy.slow_period)
            print(f"EMA {strategy.fast_period}: ${ema_fast.iloc[-1]:.2f}")
            print(f"EMA {strategy.slow_period}: ${ema_slow.iloc[-1]:.2f}")
        
        return signal
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_all_strategies():
    """Test all available strategies"""
    strategies = [
        RsiStrategy(),
        BollingerBandStrategy(),
        TrendFollowingStrategy()
    ]
    
    results = {}
    for strategy in strategies:
        signal = test_strategy_with_real_data(strategy)
        results[strategy.name] = signal
        print("\n" + "="*60 + "\n")
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for name, signal in results.items():
        print(f"{name:30s}: {signal.upper()}")
    print("="*60 + "\n")


def test_api_connection():
    """Test if API connection works (requires .env file)"""
    print("\n" + "="*60)
    print("Testing API Connection")
    print("="*60 + "\n")
    
    api_key = os.getenv('BINANCE_API_KEY')
    secret_key = os.getenv('BINANCE_SECRET_KEY')
    
    if not api_key or not secret_key:
        print("⚠️  API keys not found in .env file")
        print("   This is OK - we can still test strategies with public data")
        print("   To test API connection, add BINANCE_API_KEY and BINANCE_SECRET_KEY to .env\n")
        return False
    
    try:
        exchange = ccxt.binance({
            'apiKey': api_key,
            'secret': secret_key,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',
            }
        })
        
        # Test connection by fetching balance (or account info)
        print("Testing API connection...")
        balance = exchange.fetch_balance()
        print(f"✓ API connection successful!")
        print(f"  Available USDT: {balance.get('USDT', {}).get('free', 'N/A')}")
        return True
        
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        print("   Check your API keys in .env file")
        return False


if __name__ == "__main__":
    print("\n" + "="*60)
    print("BINANCE FUTURES TRADING BOT - TEST SCRIPT")
    print("="*60)
    
    # Test 1: API Connection (optional)
    test_api_connection()
    
    # Test 2: Test all strategies
    print("\n" + "="*60)
    print("Testing All Strategies with Real Market Data")
    print("="*60)
    test_all_strategies()
    
    print("✓ Testing complete!")
    print("\nNext steps:")
    print("1. Review the signals above")
    print("2. Run 'python main.py' to start the bot (in dry-run mode)")
    print("3. Check config.py to customize trading parameters\n")

