"""
Web Dashboard for Trading Bot
Access via Chrome browser at http://localhost:5000
"""
from flask import Flask, render_template_string, jsonify
import ccxt
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv

from config import SYMBOL, TIMEFRAME, LEVERAGE, AMOUNT
from strategies import RsiStrategy, BollingerBandStrategy, TrendFollowingStrategy

load_dotenv()

app = Flask(__name__)

# Strategy mapping
STRATEGY_MAP = {
    'RSI': RsiStrategy(),
    'BOLLINGER': BollingerBandStrategy(),
    'TREND': TrendFollowingStrategy()
}

# Current active strategy
ACTIVE_STRATEGY = 'RSI'


def get_exchange():
    """Get exchange instance (public data, no API keys needed)"""
    return ccxt.binance({
        'enableRateLimit': True,
        'options': {
            'defaultType': 'future',
        }
    })


def get_market_data(symbol=SYMBOL, timeframe=TIMEFRAME, limit=200):
    """Fetch market data"""
    try:
        exchange = get_exchange()
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None


def get_signal_data():
    """Get current signal and market data"""
    try:
        strategy = STRATEGY_MAP.get(ACTIVE_STRATEGY, STRATEGY_MAP['RSI'])
        df = get_market_data()
        
        if df is None or len(df) < 50:
            return {
                'error': 'Insufficient market data',
                'signal': 'hold',
                'price': 0
            }
        
        signal = strategy.calculate_signals(df)
        current_price = float(df['close'].iloc[-1])
        
        # Get strategy-specific data
        strategy_data = {}
        
        if isinstance(strategy, RsiStrategy):
            import pandas_ta as ta
            rsi = ta.rsi(df['close'], length=strategy.rsi_period)
            strategy_data = {
                'rsi': float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else None,
                'oversold': strategy.oversold,
                'overbought': strategy.overbought
            }
        elif isinstance(strategy, BollingerBandStrategy):
            import pandas_ta as ta
            bbands = ta.bbands(df['close'], length=strategy.period, std=strategy.std_dev)
            upper_cols = [col for col in bbands.columns if 'BBU' in str(col)]
            lower_cols = [col for col in bbands.columns if 'BBL' in str(col)]
            if upper_cols and lower_cols:
                strategy_data = {
                    'upper_band': float(bbands[upper_cols[0]].iloc[-1]),
                    'lower_band': float(bbands[lower_cols[0]].iloc[-1]),
                    'middle_band': float(bbands.iloc[:, 1].iloc[-1])
                }
        elif isinstance(strategy, TrendFollowingStrategy):
            import pandas_ta as ta
            ema_fast = ta.ema(df['close'], length=strategy.fast_period)
            ema_slow = ta.ema(df['close'], length=strategy.slow_period)
            strategy_data = {
                'ema_fast': float(ema_fast.iloc[-1]) if not pd.isna(ema_fast.iloc[-1]) else None,
                'ema_slow': float(ema_slow.iloc[-1]) if not pd.isna(ema_slow.iloc[-1]) else None,
                'fast_period': strategy.fast_period,
                'slow_period': strategy.slow_period
            }
        
        return {
            'signal': signal,
            'price': current_price,
            'strategy': ACTIVE_STRATEGY,
            'strategy_name': strategy.name,
            'symbol': SYMBOL,
            'timeframe': TIMEFRAME,
            'timestamp': datetime.now().isoformat(),
            'strategy_data': strategy_data
        }
    except Exception as e:
        return {
            'error': str(e),
            'signal': 'hold',
            'price': 0
        }


# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Trading Bot Dashboard</title>
    <meta http-equiv="refresh" content="5">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            padding: 20px;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        .header {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 20px;
            text-align: center;
        }
        
        .header h1 {
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .status-card {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 20px;
        }
        
        .signal {
            font-size: 3em;
            font-weight: bold;
            text-align: center;
            padding: 30px;
            border-radius: 10px;
            margin: 20px 0;
        }
        
        .signal.long {
            background: #10b981;
            color: white;
        }
        
        .signal.short {
            background: #ef4444;
            color: white;
        }
        
        .signal.hold {
            background: #6b7280;
            color: white;
        }
        
        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .info-item {
            background: #f3f4f6;
            padding: 20px;
            border-radius: 10px;
        }
        
        .info-label {
            font-size: 0.9em;
            color: #6b7280;
            margin-bottom: 5px;
        }
        
        .info-value {
            font-size: 1.5em;
            font-weight: bold;
            color: #111827;
        }
        
        .strategy-selector {
            background: white;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 20px;
        }
        
        .strategy-selector select {
            width: 100%;
            padding: 15px;
            font-size: 1.2em;
            border: 2px solid #e5e7eb;
            border-radius: 10px;
            background: white;
            cursor: pointer;
        }
        
        .refresh-info {
            text-align: center;
            color: white;
            margin-top: 20px;
            font-size: 0.9em;
        }
        
        .error {
            background: #fee2e2;
            color: #991b1b;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Trading Bot Dashboard</h1>
            <p>Real-time Strategy Monitoring</p>
        </div>
        
        <div class="strategy-selector">
            <label for="strategy-select"><strong>Active Strategy:</strong></label>
            <select id="strategy-select" onchange="changeStrategy(this.value)">
                <option value="RSI" {% if strategy == 'RSI' %}selected{% endif %}>RSI Strategy</option>
                <option value="BOLLINGER" {% if strategy == 'BOLLINGER' %}selected{% endif %}>Bollinger Bands Strategy</option>
                <option value="TREND" {% if strategy == 'TREND' %}selected{% endif %}>Trend Following Strategy</option>
            </select>
            <p style="margin-top: 10px; color: #6b7280; font-size: 0.9em;">
                Current: <strong>{{ strategy_name }}</strong>
            </p>
        </div>
        
        {% if error %}
        <div class="status-card error">
            <h2>Error</h2>
            <p>{{ error }}</p>
        </div>
        {% else %}
        
        <div class="status-card">
            <div class="signal {{ signal.lower() }}">
                {{ signal.upper() }}
            </div>
            
            <div class="info-grid">
                <div class="info-item">
                    <div class="info-label">Current Price</div>
                    <div class="info-value">${{ "%.2f"|format(price) }}</div>
                </div>
                
                <div class="info-item">
                    <div class="info-label">Symbol</div>
                    <div class="info-value">{{ symbol }}</div>
                </div>
                
                <div class="info-item">
                    <div class="info-label">Timeframe</div>
                    <div class="info-value">{{ timeframe }}</div>
                </div>
                
                <div class="info-item">
                    <div class="info-label">Last Update</div>
                    <div class="info-value" style="font-size: 1em;">{{ timestamp }}</div>
                </div>
            </div>
            
            {% if strategy_data %}
            <div style="margin-top: 30px;">
                <h3 style="margin-bottom: 15px;">Strategy Details</h3>
                <div class="info-grid">
                    {% if strategy_data.rsi is defined %}
                    <div class="info-item">
                        <div class="info-label">RSI Value</div>
                        <div class="info-value">{{ "%.2f"|format(strategy_data.rsi) }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Oversold Level</div>
                        <div class="info-value">{{ strategy_data.oversold }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Overbought Level</div>
                        <div class="info-value">{{ strategy_data.overbought }}</div>
                    </div>
                    {% elif strategy_data.upper_band is defined %}
                    <div class="info-item">
                        <div class="info-label">Upper Band</div>
                        <div class="info-value">${{ "%.2f"|format(strategy_data.upper_band) }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Lower Band</div>
                        <div class="info-value">${{ "%.2f"|format(strategy_data.lower_band) }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Middle Band</div>
                        <div class="info-value">${{ "%.2f"|format(strategy_data.middle_band) }}</div>
                    </div>
                    {% elif strategy_data.ema_fast is defined %}
                    <div class="info-item">
                        <div class="info-label">EMA {{ strategy_data.fast_period }}</div>
                        <div class="info-value">${{ "%.2f"|format(strategy_data.ema_fast) }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">EMA {{ strategy_data.slow_period }}</div>
                        <div class="info-value">${{ "%.2f"|format(strategy_data.ema_slow) }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Trend</div>
                        <div class="info-value">
                            {% if strategy_data.ema_fast > strategy_data.ema_slow %}
                            📈 Bullish
                            {% else %}
                            📉 Bearish
                            {% endif %}
                        </div>
                    </div>
                    {% endif %}
                </div>
            </div>
            {% endif %}
        </div>
        
        {% endif %}
        
        <div class="refresh-info">
            🔄 Auto-refreshes every 5 seconds
        </div>
    </div>
    
    <script>
        function changeStrategy(strategy) {
            fetch('/api/set_strategy?strategy=' + strategy)
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        location.reload();
                    }
                });
        }
    </script>
</body>
</html>
"""


@app.route('/')
def dashboard():
    """Main dashboard page"""
    try:
        # Get data with error handling
        data = get_signal_data()
        
        # Ensure all required variables exist with defaults
        template_vars = {
            'error': data.get('error') if 'error' in data else None,
            'signal': data.get('signal', 'hold'),
            'price': data.get('price', 0),
            'strategy': data.get('strategy', 'RSI'),
            'strategy_name': data.get('strategy_name', 'Unknown Strategy'),
            'symbol': data.get('symbol', SYMBOL),
            'timeframe': data.get('timeframe', TIMEFRAME),
            'timestamp': data.get('timestamp', datetime.now().isoformat()),
            'strategy_data': data.get('strategy_data', {})
        }
        
        return render_template_string(HTML_TEMPLATE, **template_vars)
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback_str = traceback.format_exc()
        print(f"ERROR in dashboard route: {error_msg}")
        print(traceback_str)
        
        # Return a simple error page
        error_html = f"""
        <!DOCTYPE html>
        <html>
        <head><title>Dashboard Error</title></head>
        <body style="font-family: Arial; padding: 40px; background: #f5f5f5;">
            <h1 style="color: #d32f2f;">Dashboard Error</h1>
            <p><strong>Error:</strong> {error_msg}</p>
            <details>
                <summary>Technical Details</summary>
                <pre style="background: #fff; padding: 20px; border: 1px solid #ddd; overflow: auto;">{traceback_str}</pre>
            </details>
            <p><a href="/api/data">Try API endpoint instead</a></p>
        </body>
        </html>
        """
        return error_html, 500


@app.route('/api/data')
def api_data():
    """API endpoint for JSON data"""
    return jsonify(get_signal_data())


@app.route('/api/set_strategy')
def set_strategy():
    """API endpoint to change strategy"""
    global ACTIVE_STRATEGY
    from flask import request
    strategy = request.args.get('strategy', 'RSI').upper()
    
    if strategy in STRATEGY_MAP:
        ACTIVE_STRATEGY = strategy
        return jsonify({'success': True, 'strategy': strategy})
    else:
        return jsonify({'success': False, 'error': 'Invalid strategy'})


if __name__ == '__main__':
    print("=" * 60)
    print("Trading Bot Web Dashboard")
    print("=" * 60)
    print("\n📊 Open your Chrome browser and go to:")
    print("   http://localhost:5000")
    print("\n🔄 The dashboard auto-refreshes every 5 seconds")
    print("🛑 Press Ctrl+C to stop\n")
    print("=" * 60 + "\n")
    
    try:
        app.run(debug=True, host='127.0.0.1', port=5000, threaded=True)
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"\n❌ Port 5000 is already in use!")
            print("Try a different port or stop the other process.")
            print("To use a different port, edit web_dashboard.py and change port=5000 to port=5001\n")
        else:
            print(f"Error: {e}")

