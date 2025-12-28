"""
Binance Futures Trading Bot - Main Entry Point
"""
import ccxt
import pandas as pd
import time
import os
from datetime import datetime
from dotenv import load_dotenv

from config import SYMBOL, TIMEFRAME, LEVERAGE, AMOUNT
from strategies import RsiStrategy, BollingerBandStrategy, TrendFollowingStrategy

# Load environment variables
load_dotenv()

# ============================================
# STRATEGY SELECTOR - Change this to switch strategies instantly
# ============================================
ACTIVE_STRATEGY = 'RSI'  # Options: 'RSI', 'BOLLINGER', 'TREND'

# Strategy mapping
STRATEGY_MAP = {
    'RSI': RsiStrategy(),
    'BOLLINGER': BollingerBandStrategy(),
    'TREND': TrendFollowingStrategy()
}


class TradingBot:
    """Main trading bot class"""
    
    def __init__(self):
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.secret_key = os.getenv('BINANCE_SECRET_KEY')
        
        if not self.api_key or not self.secret_key:
            raise ValueError("BINANCE_API_KEY and BINANCE_SECRET_KEY must be set in .env file")
        
        # Initialize exchange connection
        self.exchange = ccxt.binance({
            'apiKey': self.api_key,
            'secret': self.secret_key,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',  # Use futures API
            }
        })
        
        # Set leverage
        try:
            self.exchange.set_leverage(LEVERAGE, SYMBOL)
            print(f"✓ Leverage set to {LEVERAGE}x for {SYMBOL}")
        except Exception as e:
            print(f"Warning: Could not set leverage: {e}")
        
        # Get active strategy
        if ACTIVE_STRATEGY not in STRATEGY_MAP:
            raise ValueError(f"Unknown strategy: {ACTIVE_STRATEGY}. Available: {list(STRATEGY_MAP.keys())}")
        
        self.strategy = STRATEGY_MAP[ACTIVE_STRATEGY]
        print(f"✓ Active Strategy: {self.strategy.name}")
        
        # Position tracking
        self.current_position = None
        self.entry_price = None
    
    def fetch_ohlcv(self, symbol, timeframe, limit=200):
        """Fetch OHLCV data from exchange"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"Error fetching OHLCV data: {e}")
            return None
    
    def get_current_position(self):
        """Get current open position"""
        try:
            positions = self.exchange.fetch_positions([SYMBOL])
            for position in positions:
                if position['contracts'] and abs(float(position['contracts'])) > 0:
                    return {
                        'side': 'long' if float(position['contracts']) > 0 else 'short',
                        'size': abs(float(position['contracts'])),
                        'entry_price': float(position['entryPrice']) if position['entryPrice'] else None,
                        'unrealized_pnl': float(position['unrealizedPnl']) if position['unrealizedPnl'] else 0
                    }
            return None
        except Exception as e:
            print(f"Error fetching position: {e}")
            return None
    
    def place_order(self, side, amount, symbol=SYMBOL):
        """
        Place a market order
        
        Args:
            side: 'buy' for long, 'sell' for short
            amount: Order size in USDT
            symbol: Trading pair
        """
        try:
            # For futures: 'buy' = open long, 'sell' = open short
            # To close: opposite side with same size
            order = self.exchange.create_market_order(symbol, side, amount)
            print(f"✓ Order placed: {side} {amount} {symbol}")
            return order
        except Exception as e:
            print(f"Error placing order: {e}")
            return None
    
    def close_position(self, position):
        """Close current position"""
        try:
            # Determine close side (opposite of position side)
            close_side = 'sell' if position['side'] == 'long' else 'buy'
            # Use position size to close
            close_size = position['size']
            
            # Note: In real trading, you'd need to convert size properly
            # This is a simplified version
            print(f"Closing {position['side']} position of size {close_size}")
            # Uncomment below for actual trading:
            # self.place_order(close_side, close_size)
            print(f"✓ Position closed")
            return True
        except Exception as e:
            print(f"Error closing position: {e}")
            return False
    
    def execute_strategy(self):
        """Execute trading strategy logic"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Executing strategy...")
        
        # Fetch market data
        df = self.fetch_ohlcv(SYMBOL, TIMEFRAME)
        if df is None or len(df) < 50:  # Need enough data for indicators
            print("Insufficient market data")
            return
        
        # Get current position
        position = self.get_current_position()
        
        # Calculate signal from strategy
        signal = self.strategy.calculate_signals(df)
        current_price = df['close'].iloc[-1]
        
        print(f"Current Price: ${current_price:.2f}")
        print(f"Signal: {signal.upper()}")
        
        # Execute trading logic
        if position:
            # We have an open position
            print(f"Current Position: {position['side'].upper()} at ${position['entry_price']:.2f}")
            
            # Check if we should exit
            if signal == 'hold' or (signal == 'long' and position['side'] == 'short') or (signal == 'short' and position['side'] == 'long'):
                # Signal changed or opposite signal - close position
                print(f"Signal changed or opposite signal detected. Closing position...")
                self.close_position(position)
            else:
                # Hold position
                pnl_pct = (current_price - position['entry_price']) / position['entry_price'] * 100
                if position['side'] == 'short':
                    pnl_pct = -pnl_pct
                print(f"Holding position. PnL: {pnl_pct:.2f}%")
        
        else:
            # No open position - check if we should enter
            if signal == 'long':
                print(f"Opening LONG position...")
                # For dry run, just print. Uncomment for actual trading:
                # self.place_order('buy', AMOUNT / current_price)
                print(f"[DRY RUN] Would buy {AMOUNT / current_price:.4f} {SYMBOL.split('/')[0]} at ${current_price:.2f}")
            elif signal == 'short':
                print(f"Opening SHORT position...")
                # For dry run, just print. Uncomment for actual trading:
                # self.place_order('sell', AMOUNT / current_price)
                print(f"[DRY RUN] Would sell {AMOUNT / current_price:.4f} {SYMBOL.split('/')[0]} at ${current_price:.2f}")
            else:
                print("No signal - waiting...")
    
    def run(self, interval=60):
        """
        Main bot loop
        
        Args:
            interval: Seconds between each strategy execution
        """
        print("=" * 60)
        print("Binance Futures Trading Bot Started")
        print("=" * 60)
        print(f"Symbol: {SYMBOL}")
        print(f"Timeframe: {TIMEFRAME}")
        print(f"Leverage: {LEVERAGE}x")
        print(f"Amount: ${AMOUNT}")
        print(f"Strategy: {self.strategy.name}")
        print("=" * 60)
        print("\n⚠️  DRY RUN MODE - No actual orders will be placed")
        print("Uncomment order placement code in main.py for live trading\n")
        
        try:
            while True:
                try:
                    self.execute_strategy()
                    print(f"\nWaiting {interval} seconds until next execution...")
                    time.sleep(interval)
                except KeyboardInterrupt:
                    print("\n\nBot stopped by user")
                    break
                except Exception as e:
                    print(f"Error in main loop: {e}")
                    print("Retrying in 10 seconds...")
                    time.sleep(10)
        except Exception as e:
            print(f"Fatal error: {e}")
        finally:
            print("Bot shutdown complete")


if __name__ == "__main__":
    try:
        bot = TradingBot()
        bot.run(interval=60)  # Run every 60 seconds
    except Exception as e:
        print(f"Failed to start bot: {e}")

