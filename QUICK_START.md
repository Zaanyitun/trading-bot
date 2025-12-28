# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies

```bash
pip3 install -r requirements.txt
```

Required packages:
- `ccxt` - Exchange API library
- `pandas` - Data analysis
- `pandas-ta` - Technical indicators
- `python-dotenv` - Environment variables

### Step 2: Test Your Strategies

```bash
python3 test_bot.py
```

This will:
- ✅ Fetch real market data from Binance (no API keys needed)
- ✅ Test all 3 strategies (RSI, Bollinger Bands, EMA Trend)
- ✅ Show current trading signals
- ✅ **No orders placed** - completely safe!

### Step 3: Run the Bot

#### Option A: Web Dashboard (Recommended for Testing)

```bash
python3 web_dashboard.py
```

Then open **Chrome** and go to: **http://localhost:5001**

**Note:** Using port 5001 because macOS AirPlay uses port 5000

The dashboard will:
- ✅ Show real-time signals in your browser
- ✅ Display current price and indicators
- ✅ Let you switch strategies with a dropdown
- ✅ Auto-refresh every 5 seconds
- ✅ Beautiful, modern UI

#### Option B: Command Line

```bash
python3 main.py
```

The bot will:
- Run in **DRY RUN mode** by default
- Show what it WOULD trade (but doesn't actually trade)
- Run every 60 seconds
- Press `Ctrl+C` to stop

## 🔄 Switch Strategies

Edit `main.py` line 20:

```python
ACTIVE_STRATEGY = 'RSI'  # Change to: 'BOLLINGER' or 'TREND'
```

## 🔐 Enable Live Trading (⚠️ USE WITH CAUTION)

1. Set up `.env` file:
```bash
# Create .env file
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here
```

2. Uncomment order placement code in `main.py` (around lines 140-150)

3. Start with small amounts in `config.py`:
```python
AMOUNT = 10  # Start small!
```

## 📊 Strategy Overview

| Strategy | Signal Logic |
|----------|-------------|
| **RSI** | Long: RSI < 30<br>Short: RSI > 70 |
| **BOLLINGER** | Long: Price < Lower Band<br>Short: Price > Upper Band |
| **TREND** | Long: EMA 50 crosses above EMA 200<br>Short: EMA 50 crosses below EMA 200 |

## 🛡️ Safety Features

- ✅ Dry-run mode by default
- ✅ Environment variables for API keys (not in code)
- ✅ Modular architecture (easy to add/remove strategies)
- ✅ Error handling and retries

## 📝 Configuration

Edit `config.py` to customize:
- Trading pair (default: ETH/USDT)
- Timeframe (default: 15m)
- Leverage (default: 10x)
- Amount per trade (default: $100)

## 🆘 Need Help?

- See `TESTING.md` for detailed testing guide
- See `README.md` for full documentation
- Check strategy logic in `strategies.py`

