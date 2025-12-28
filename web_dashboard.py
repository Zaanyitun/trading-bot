"""
Web Dashboard for Trading Bot - Fixed Version
Access via Chrome browser at http://localhost:5000
"""
from flask import Flask, render_template_string, jsonify
import ccxt
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv

from config import SYMBOL, TIMEFRAME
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
                'price': 0,
                'strategy': ACTIVE_STRATEGY,
                'strategy_name': strategy.name,
                'symbol': SYMBOL,
                'timeframe': TIMEFRAME,
                'timestamp': datetime.now().isoformat(),
                'strategy_data': {}
            }
        
        signal = strategy.calculate_signals(df)
        current_price = float(df['close'].iloc[-1])
        
        # Get strategy-specific data
        strategy_data = {}
        
        try:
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
        except Exception as e:
            print(f"Warning: Could not get strategy data: {e}")
            strategy_data = {}
        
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
        print(f"Error in get_signal_data: {e}")
        import traceback
        traceback.print_exc()
        return {
            'error': str(e),
            'signal': 'hold',
            'price': 0,
            'strategy': ACTIVE_STRATEGY,
            'strategy_name': 'Error',
            'symbol': SYMBOL,
            'timeframe': TIMEFRAME,
            'timestamp': datetime.now().isoformat(),
            'strategy_data': {}
        }


# Simplified HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Trading Bot Dashboard</title>
    <meta http-equiv="refresh" content="5">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            padding: 20px;
            min-height: 100vh;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 20px;
            text-align: center;
        }
        .header h1 { color: #667eea; font-size: 2.5em; margin-bottom: 10px; }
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
            color: white;
        }
        .signal.long { background: #10b981; }
        .signal.short { background: #ef4444; }
        .signal.hold { background: #6b7280; }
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
                    <div class="info-value" style="font-size: 1em;">{{ timestamp[:19] }}</div>
                </div>
            </div>
            
            {% if strategy_data and strategy_data.rsi is defined %}
            <div style="margin-top: 30px;">
                <h3 style="margin-bottom: 15px;">RSI Details</h3>
                <div class="info-grid">
                    <div class="info-item">
                        <div class="info-label">RSI Value</div>
                        <div class="info-value">{{ "%.2f"|format(strategy_data.rsi) if strategy_data.rsi else 'N/A' }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Oversold Level</div>
                        <div class="info-value">{{ strategy_data.oversold }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Overbought Level</div>
                        <div class="info-value">{{ strategy_data.overbought }}</div>
                    </div>
                </div>
            </div>
            {% elif strategy_data and strategy_data.upper_band is defined %}
            <div style="margin-top: 30px;">
                <h3 style="margin-bottom: 15px;">Bollinger Bands</h3>
                <div class="info-grid">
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
                </div>
            </div>
            {% elif strategy_data and strategy_data.ema_fast is defined %}
            <div style="margin-top: 30px;">
                <h3 style="margin-bottom: 15px;">EMA Trend</h3>
                <div class="info-grid">
                    <div class="info-item">
                        <div class="info-label">EMA {{ strategy_data.fast_period }}</div>
                        <div class="info-value">${{ "%.2f"|format(strategy_data.ema_fast) if strategy_data.ema_fast else 'N/A' }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">EMA {{ strategy_data.slow_period }}</div>
                        <div class="info-value">${{ "%.2f"|format(strategy_data.ema_slow) if strategy_data.ema_slow else 'N/A' }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Trend</div>
                        <div class="info-value">
                            {% if strategy_data.ema_fast and strategy_data.ema_slow and strategy_data.ema_fast > strategy_data.ema_slow %}
                            📈 Bullish
                            {% else %}
                            📉 Bearish
                            {% endif %}
                        </div>
                    </div>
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
        data = get_signal_data()
        
        template_vars = {
            'error': data.get('error'),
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
        print(f"ERROR in dashboard: {error_msg}")
        print(traceback_str)
        
        return f"""
        <html>
        <body style="font-family: Arial; padding: 40px;">
            <h1>Dashboard Error</h1>
            <p><strong>Error:</strong> {error_msg}</p>
            <pre>{traceback_str}</pre>
        </body>
        </html>
        """, 500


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
    print("   http://localhost:5001")
    print("   (Note: Using port 5001 because macOS AirPlay uses port 5000)")
    print("\n🔄 Auto-refreshes every 5 seconds")
    print("🛑 Press Ctrl+C to stop\n")
    print("=" * 60 + "\n")
    
    try:
        # Use port 5001 because macOS AirPlay uses port 5000
        app.run(debug=False, host='127.0.0.1', port=5001, threaded=True)
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"\n❌ Port 5001 is already in use!")
            print("Try: lsof -ti:5001 | xargs kill")
        else:
            print(f"Error: {e}")

