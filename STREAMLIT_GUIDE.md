# Streamlit Trading Bot Dashboard Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install streamlit plotly
```

Or install all requirements:

```bash
pip install -r requirements.txt
```

### 2. Run the Dashboard

```bash
streamlit run streamlit_app.py
```

The dashboard will automatically open in your default browser at `http://localhost:8501`

## 📊 Features

### Dynamic Symbol Selection
- Select from multiple trading pairs: BTC/USDT, ETH/USDT, SOL/USDT, BNB/USDT, etc.
- Changes apply instantly

### Investment Amount Control
- Set trade amount in USDT via sidebar
- No need to edit code files

### Interactive Price Charts
- **Candlestick charts** using Plotly
- **Strategy indicators overlay**:
  - RSI Strategy: Shows RSI indicator in separate subplot
  - Bollinger Bands: Shows upper, middle, and lower bands on price chart
  - Trend Following: Shows EMA 50 and EMA 200 lines
- **Volume chart** at the bottom
- **Zoom, pan, and hover** for detailed analysis

### 1-Year Backtesting Engine
- **Run backtests** on historical data (30-365 days)
- **Pagination** automatically handles exchange API limits
- **Metrics displayed**:
  - Total Trades
  - Win Rate (%)
  - Net Profit (amount and %)
  - Final Balance
  - Max Drawdown (%)
- **Equity curve chart** showing balance over time
- **Trade history table** with all executed trades

## 🎯 How to Use

### Sidebar Controls

1. **Select Trading Pair**: Choose from dropdown (BTC/USDT, ETH/USDT, etc.)
2. **Trade Amount**: Set how much USDT to invest per trade
3. **Select Strategy**: Choose RSI, Bollinger Bands, or Trend Following
4. **Timeframe**: Select chart timeframe (1m, 5m, 15m, 1h, 4h, 1d)

### Backtesting

1. Set **Backtest Period** (slider: 30-365 days)
2. Set **Initial Balance** (starting capital in USDT)
3. Click **"🚀 Run Backtest"** button
4. Wait for results (may take 1-2 minutes for 1 year of data)

### Reading the Charts

- **Green candles**: Price closed higher than it opened (bullish)
- **Red candles**: Price closed lower than it opened (bearish)
- **Signal colors**:
  - 🟢 LONG: Strategy suggests buying
  - 🔴 SHORT: Strategy suggests selling
  - 🟡 HOLD: No clear signal

## 🔧 Technical Details

### Data Fetching

- Uses **ccxt** library to fetch real-time data from Binance
- **No API keys required** for market data (public endpoints)
- Automatically handles rate limiting

### Backtesting Algorithm

1. Fetches historical data using pagination (handles 1000 candle limit)
2. Simulates trading by:
   - Opening positions on signal changes
   - Closing positions when signal reverses
   - Tracking profit/loss for each trade
3. Calculates metrics:
   - Win rate from winning vs losing trades
   - Net profit from all trades
   - Max drawdown from equity curve

### Strategy Indicators

- **RSI**: Relative Strength Index (14-period default)
- **Bollinger Bands**: 20-period SMA with 2 standard deviations
- **EMA Crossover**: 50-period and 200-period Exponential Moving Averages

## ⚠️ Important Notes

1. **Backtesting Time**: Full 1-year backtests may take 1-2 minutes due to data fetching
2. **Data Availability**: Historical data depends on Binance exchange availability
3. **Strategy Limitations**: These are simplified strategies for educational purposes
4. **Not Financial Advice**: Always do your own research before trading

## 🐛 Troubleshooting

### "Module not found" errors
```bash
pip install streamlit plotly ccxt pandas pandas-ta
```

### Charts not displaying
- Check internet connection (needs to fetch Binance data)
- Try refreshing the page
- Check browser console for errors

### Backtest taking too long
- Reduce the backtest period (try 30 days first)
- Use a longer timeframe (4h or 1d instead of 15m)

### Port already in use
If port 8501 is busy, Streamlit will automatically try the next port (8502, 8503, etc.)

## 📝 Next Steps

1. **Test different strategies** on various symbols
2. **Compare backtest results** across different timeframes
3. **Adjust strategy parameters** in `strategies.py` if needed
4. **Implement your own strategies** by extending the `TradingStrategy` base class

## 🎓 Learning Resources

- **Streamlit**: https://docs.streamlit.io
- **Plotly**: https://plotly.com/python
- **ccxt**: https://docs.ccxt.com
- **Technical Analysis**: Study RSI, Bollinger Bands, and EMA indicators

