"""
Configuration file for Binance Futures Trading Bot
"""
# Trading Pair
SYMBOL = 'ETH/USDT'

# Timeframe (ccxt format: 1m, 5m, 15m, 1h, 4h, 1d, etc.)
TIMEFRAME = '15m'

# Leverage for futures trading (1-125 on Binance)
LEVERAGE = 10

# Trading amount (in USDT)
AMOUNT = 100

# Position type: 'long', 'short', or None (None means no position)
CURRENT_POSITION = None

# Risk Management
MAX_POSITION_SIZE = 1000  # Maximum position size in USDT
STOP_LOSS_PERCENT = 2.0  # Stop loss percentage (2% = exit if loss > 2%)
TAKE_PROFIT_PERCENT = 4.0  # Take profit percentage (4% = exit if profit > 4%)

