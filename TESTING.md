# Testing Guide

This guide shows you how to test your trading bot before using real money.

## Quick Start Testing

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

Or if you're using Python 3:

```bash
pip3 install -r requirements.txt
```

### Step 2: Run the Test Script

```bash
python test_bot.py
```

Or:

```bash
python3 test_bot.py
```

This test script will:
- ✅ Test API connection (if you have .env file set up)
- ✅ Test all 3 strategies with real Binance market data
- ✅ Show current trading signals (LONG, SHORT, or HOLD)
- ✅ Display strategy-specific indicators (RSI values, Bollinger Bands, EMA values)
- ⚠️ **No real orders are placed** - completely safe!

## What to Expect

When you run `test_bot.py`, you'll see output like this:

```
============================================================
BINANCE FUTURES TRADING BOT - TEST SCRIPT
============================================================

============================================================
Testing API Connection
============================================================

⚠️  API keys not found in .env file
   This is OK - we can still test strategies with public data
   To test API connection, add BINANCE_API_KEY and BINANCE_SECRET_KEY to .env

============================================================
Testing All Strategies with Real Market Data
============================================================

============================================================
Testing Strategy: RSI Strategy
Symbol: ETH/USDT | Timeframe: 15m
============================================================

Fetching market data...
✓ Fetched 200 candles
Date range: 2024-01-01 to 2024-01-15
Latest price: $2500.00

Calculating signals...

============================================================
RESULT: Signal = LONG
============================================================

Latest RSI: 28.50
```

## Testing Individual Strategies

You can also test strategies individually in Python:

```python
from strategies import RsiStrategy
from test_bot import test_strategy_with_real_data

# Test RSI strategy
strategy = RsiStrategy()
signal = test_strategy_with_real_data(strategy)
print(f"Signal: {signal}")
```

## Testing API Connection

To test if your API keys work:

1. Create a `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

2. Edit `.env` and add your keys:
```
BINANCE_API_KEY=your_key_here
BINANCE_SECRET_KEY=your_secret_here
```

3. Run the test:
```bash
python test_bot.py
```

You should see:
```
✓ API connection successful!
  Available USDT: 1000.00
```

## Testing the Main Bot (Dry Run)

The main bot runs in **dry-run mode** by default. This means it will:
- ✅ Fetch real market data
- ✅ Calculate signals
- ✅ Show what orders it WOULD place
- ❌ **NOT place any real orders**

To test the main bot:

```bash
python main.py
```

You'll see output like:
```
============================================================
Binance Futures Trading Bot Started
============================================================
Symbol: ETH/USDT
Timeframe: 15m
Leverage: 10x
Amount: $100
Strategy: RSI Strategy
============================================================

⚠️  DRY RUN MODE - No actual orders will be placed
Uncomment order placement code in main.py for live trading

[2024-01-15 10:30:00] Executing strategy...
Current Price: $2500.00
Signal: LONG
[DRY RUN] Would buy 0.0400 ETH/USDT at $2500.00
```

## Next Steps

1. ✅ Run `test_bot.py` to verify strategies work
2. ✅ Run `main.py` in dry-run mode to see the bot loop
3. ✅ Switch strategies by changing `ACTIVE_STRATEGY` in `main.py`
4. ✅ Monitor for a few hours/days in dry-run mode
5. ⚠️ Only enable live trading when you're confident!

## Common Issues

### "Module not found" errors

Install dependencies:
```bash
pip install -r requirements.txt
```

### "API connection failed"

- Check your `.env` file exists
- Verify API keys are correct
- Make sure API keys have Futures trading permissions enabled in Binance

### "Insufficient market data"

- The bot needs at least 50-200 candles for indicators
- Try a different timeframe or wait for more data

