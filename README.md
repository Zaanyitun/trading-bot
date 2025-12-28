# Binance Futures Trading Bot

A modular, strategy-based trading bot for Binance Futures built with Python and ccxt.

## Features

- 🔄 **Hot-swappable strategies** - Switch trading strategies by changing one variable
- 📊 **Multiple built-in strategies** - RSI, Bollinger Bands, EMA Trend Following
- 🛡️ **Modular architecture** - Easy to add new strategies
- 🔒 **Secure** - API keys stored in .env file (not in code)
- 🧪 **Dry run mode** - Test strategies without risking real money

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
cp .env.example .env
```

Edit `.env` and add your Binance API credentials:
```
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here
```

**Important:** Make sure your API keys have Futures trading permissions enabled in your Binance account settings.

## Usage

### Configuration

Edit `config.py` to customize trading parameters:
- `SYMBOL`: Trading pair (default: 'ETH/USDT')
- `TIMEFRAME`: Timeframe (default: '15m')
- `LEVERAGE`: Leverage multiplier (default: 10)
- `AMOUNT`: Trading amount in USDT (default: 100)

### Switching Strategies

To switch strategies, simply change the `ACTIVE_STRATEGY` variable in `main.py`:

```python
ACTIVE_STRATEGY = 'RSI'  # Options: 'RSI', 'BOLLINGER', 'TREND'
```

Available strategies:
- **RSI**: Long when RSI < 30, Short when RSI > 70
- **BOLLINGER**: Mean reversion using Bollinger Bands
- **TREND**: EMA crossover strategy (EMA 50/200)

### Testing

Before running the bot with real money, test your strategies:

```bash
python test_bot.py
```

This will:
- Test API connection (if keys are set)
- Test all strategies with real market data
- Show current signals without placing any orders

### Running the Bot

#### Option 1: Command Line

```bash
python main.py
```

**Note:** The bot runs in **DRY RUN mode** by default. Orders are printed but not executed. To enable live trading, uncomment the order placement code in `main.py`.

#### Option 2: Web Dashboard (Chrome Browser)

For a visual interface, run the web dashboard:

```bash
python web_dashboard.py
```

Then open Chrome and go to: **http://localhost:5001** (Note: Port 5001 because macOS AirPlay uses port 5000)

The dashboard shows:
- Real-time trading signals (LONG/SHORT/HOLD)
- Current price and market data
- Strategy-specific indicators (RSI, Bollinger Bands, EMA)
- Switch strategies with a dropdown
- Auto-refreshes every 5 seconds

## Project Structure

```
.
├── main.py           # Main bot loop and execution
├── strategies.py     # Strategy classes (base + implementations)
├── config.py         # Trading configuration
├── requirements.txt  # Python dependencies
├── .env.example      # Environment variable template
└── README.md         # This file
```

## Adding New Strategies

1. Open `strategies.py`
2. Create a new class inheriting from `TradingStrategy`
3. Implement the `calculate_signals()` method
4. Add the strategy to `STRATEGY_MAP` in `main.py`

Example:
```python
class MyNewStrategy(TradingStrategy):
    def __init__(self):
        super().__init__("My New Strategy")
    
    def calculate_signals(self, df):
        # Your logic here
        return 'long'  # or 'short' or 'hold'
```

## Safety Warnings

⚠️ **This bot trades with real money. Use at your own risk.**

- Always test strategies in dry run mode first
- Start with small amounts
- Monitor the bot regularly
- Understand the strategies before using them
- Consider implementing stop-loss and take-profit mechanisms
- Never share your API keys

## Disclaimer

This software is for educational purposes only. Trading cryptocurrencies involves substantial risk of loss. Past performance does not guarantee future results. Always do your own research and never invest more than you can afford to lose.

