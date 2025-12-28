# Testing in Chrome - Web Dashboard Guide

## 🚀 Quick Start

### Step 1: Install Flask (if not already installed)

```bash
pip3 install flask
```

Or install all requirements:

```bash
pip3 install -r requirements.txt
```

### Step 2: Run the Web Dashboard

```bash
python3 web_dashboard.py
```

You should see:

```
============================================================
Trading Bot Web Dashboard
============================================================

📊 Open your Chrome browser and go to:
   http://localhost:5000

🔄 The dashboard auto-refreshes every 5 seconds
🛑 Press Ctrl+C to stop

============================================================
```

### Step 3: Open in Chrome

1. Open **Google Chrome** browser
2. Go to: **http://localhost:5001**
3. You should see the trading bot dashboard!

**Note:** We use port 5001 because macOS AirPlay Receiver uses port 5000 by default.

## 📊 What You'll See

The dashboard displays:

### Main Signal Card
- **Large signal display**: LONG (green), SHORT (red), or HOLD (gray)
- Current price
- Trading symbol and timeframe
- Last update timestamp

### Strategy Selector
- Dropdown to switch between strategies:
  - RSI Strategy
  - Bollinger Bands Strategy
  - Trend Following Strategy

### Strategy Details
- **RSI Strategy**: Shows RSI value, oversold/overbought levels
- **Bollinger Bands**: Shows upper, lower, and middle bands
- **Trend Strategy**: Shows EMA values and trend direction (Bullish/Bearish)

## 🔄 Features

- ✅ **Auto-refresh**: Updates every 5 seconds automatically
- ✅ **Real-time data**: Fetches live data from Binance
- ✅ **No API keys needed**: Uses public market data
- ✅ **Strategy switching**: Change strategies instantly via dropdown
- ✅ **Beautiful UI**: Modern, responsive design

## 🧪 Testing Workflow

1. **Start the dashboard**: `python3 web_dashboard.py`
2. **Open Chrome**: Go to `http://localhost:5000`
3. **Watch signals**: Observe how signals change over time
4. **Switch strategies**: Try different strategies from the dropdown
5. **Compare**: See how different strategies react to the same market conditions

## 🛠️ Troubleshooting

### "Address already in use" error

The port 5000 is already in use. Either:
- Stop the other process using port 5000
- Or change the port in `web_dashboard.py`:
  ```python
  app.run(debug=True, host='0.0.0.0', port=5001)  # Change to 5001
  ```

### "Module not found: flask"

Install Flask:
```bash
pip3 install flask
```

### Dashboard shows errors

- Check your internet connection (needs to fetch Binance data)
- Make sure `pandas-ta` is installed: `pip3 install pandas-ta`
- Check the terminal output for error messages

### Page not loading in Chrome

- Make sure the dashboard is running (check terminal)
- Try `http://127.0.0.1:5000` instead of `localhost:5000`
- Check if your firewall is blocking port 5000

## 💡 Tips

- **Keep the terminal open**: You'll see any errors there
- **Multiple browsers**: You can open the dashboard in multiple browser tabs
- **Mobile friendly**: The dashboard works on mobile browsers too!
- **No trading**: This dashboard only shows signals - it doesn't place any orders

## 🔗 API Endpoints

The dashboard also provides API endpoints:

- `http://localhost:5001/api/data` - Get JSON data
- `http://localhost:5001/api/set_strategy?strategy=RSI` - Change strategy programmatically

Example API call:
```bash
curl http://localhost:5001/api/data
```

## Next Steps

After testing in the web dashboard:
1. ✅ Verify strategies work correctly
2. ✅ Understand signal generation
3. ✅ Test strategy switching
4. ✅ Then move to `main.py` for automated trading (in dry-run mode)

