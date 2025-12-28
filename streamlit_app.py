"""
Streamlit Trading Bot Dashboard
Dynamic UI with interactive charts and backtesting
"""
import streamlit as st
import ccxt
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import time

from config import TIMEFRAME
from strategies import RsiStrategy, BollingerBandStrategy, TrendFollowingStrategy
from backtest import fetch_historical_data, run_backtest

# Page config
st.set_page_config(
    page_title="Trading Bot Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'exchange' not in st.session_state:
    st.session_state.exchange = ccxt.binance({
        'enableRateLimit': True,
        'options': {
            'defaultType': 'future',
        }
    })

# Strategy mapping
STRATEGY_MAP = {
    'RSI Strategy': RsiStrategy(),
    'Bollinger Bands Strategy': BollingerBandStrategy(),
    'Trend Following Strategy': TrendFollowingStrategy()
}


def fetch_ohlcv_data(symbol, timeframe, limit=200):
    """Fetch OHLCV data from exchange"""
    try:
        ohlcv = st.session_state.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        return df
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return None


def get_strategy_indicators(df, strategy_name, strategy):
    """Get indicator data for plotting"""
    indicators = {}
    
    try:
        if isinstance(strategy, RsiStrategy):
            import pandas_ta as ta
            rsi = ta.rsi(df['close'], length=strategy.rsi_period)
            indicators['rsi'] = rsi
            
        elif isinstance(strategy, BollingerBandStrategy):
            import pandas_ta as ta
            bbands = ta.bbands(df['close'], length=strategy.period, std=strategy.std_dev)
            upper_cols = [col for col in bbands.columns if 'BBU' in str(col)]
            lower_cols = [col for col in bbands.columns if 'BBL' in str(col)]
            if upper_cols and lower_cols:
                indicators['bb_upper'] = bbands[upper_cols[0]]
                indicators['bb_middle'] = bbands.iloc[:, 1]  # Middle band
                indicators['bb_lower'] = bbands[lower_cols[0]]
                
        elif isinstance(strategy, TrendFollowingStrategy):
            import pandas_ta as ta
            indicators['ema_fast'] = ta.ema(df['close'], length=strategy.fast_period)
            indicators['ema_slow'] = ta.ema(df['close'], length=strategy.slow_period)
    except Exception as e:
        st.warning(f"Could not calculate indicators: {e}")
    
    return indicators


def create_candlestick_chart(df, strategy_name, strategy, indicators):
    """Create interactive candlestick chart with strategy indicators"""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        row_heights=[0.7, 0.3],
        subplot_titles=('Price Chart with Indicators', 'Volume')
    )
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df['timestamp'],
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name='Price'
        ),
        row=1, col=1
    )
    
    # Add strategy indicators
    if 'bb_upper' in indicators:
        # Bollinger Bands
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=indicators['bb_upper'],
                name='Upper Band',
                line=dict(color='rgba(250,128,114,0.5)', width=1)
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=indicators['bb_middle'],
                name='Middle Band',
                line=dict(color='blue', width=1, dash='dash')
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=indicators['bb_lower'],
                name='Lower Band',
                line=dict(color='rgba(250,128,114,0.5)', width=1),
                fill='tonexty',
                fillcolor='rgba(250,128,114,0.1)'
            ),
            row=1, col=1
        )
    
    elif 'ema_fast' in indicators:
        # EMA lines
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=indicators['ema_fast'],
                name=f'EMA {strategy.fast_period}',
                line=dict(color='orange', width=2)
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=indicators['ema_slow'],
                name=f'EMA {strategy.slow_period}',
                line=dict(color='purple', width=2)
            ),
            row=1, col=1
        )
    
    elif 'rsi' in indicators:
        # RSI in separate subplot
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=indicators['rsi'],
                name='RSI',
                line=dict(color='purple', width=2)
            ),
            row=2, col=1
        )
        # Add overbought/oversold lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1, annotation_text="Overbought (70)")
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1, annotation_text="Oversold (30)")
    
    # Volume chart
    colors = ['red' if df['close'].iloc[i] < df['open'].iloc[i] else 'green' 
              for i in range(len(df))]
    fig.add_trace(
        go.Bar(
            x=df['timestamp'],
            y=df['volume'],
            name='Volume',
            marker_color=colors,
            showlegend=False
        ),
        row=2, col=1
    )
    
    # Update layout
    fig.update_layout(
        title=f'{strategy_name} - {df["timestamp"].iloc[-1].strftime("%Y-%m-%d %H:%M")}',
        xaxis_rangeslider_visible=False,
        height=700,
        hovermode='x unified'
    )
    
    fig.update_yaxes(title_text="Price (USDT)", row=1, col=1)
    if 'rsi' not in indicators:
        fig.update_yaxes(title_text="RSI", row=2, col=1, range=[0, 100])
    else:
        fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    return fig


# Sidebar
st.sidebar.title("⚙️ Trading Bot Settings")

# Symbol selection
symbols = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT', 'ADA/USDT', 'XRP/USDT', 'DOGE/USDT']
selected_symbol = st.sidebar.selectbox(
    "Select Trading Pair",
    symbols,
    index=1  # Default to ETH/USDT
)

# Trade amount
trade_amount = st.sidebar.number_input(
    "Trade Amount (USDT)",
    min_value=10.0,
    max_value=10000.0,
    value=100.0,
    step=10.0,
    help="Amount to invest per trade"
)

# Strategy selection
selected_strategy_name = st.sidebar.selectbox(
    "Select Strategy",
    list(STRATEGY_MAP.keys()),
    index=0
)

selected_strategy = STRATEGY_MAP[selected_strategy_name]

# Timeframe
timeframes = ['1m', '5m', '15m', '30m', '1h', '4h', '1d']
selected_timeframe = st.sidebar.selectbox(
    "Timeframe",
    timeframes,
    index=2  # Default to 15m
)

st.sidebar.markdown("---")

# Backtest settings
st.sidebar.subheader("📊 Backtesting")
backtest_days = st.sidebar.slider(
    "Backtest Period (days)",
    min_value=30,
    max_value=365,
    value=365,
    step=30
)

initial_balance = st.sidebar.number_input(
    "Initial Balance (USDT)",
    min_value=100.0,
    max_value=100000.0,
    value=1000.0,
    step=100.0
)

run_backtest_btn = st.sidebar.button("🚀 Run Backtest", type="primary")

# Main content
st.title("🤖 Trading Bot Dashboard")
st.markdown("---")

# Fetch and display current data
with st.spinner(f"Fetching data for {selected_symbol}..."):
    df = fetch_ohlcv_data(selected_symbol, selected_timeframe, limit=200)

if df is not None and len(df) > 0:
    # Calculate signal
    signal = selected_strategy.calculate_signals(df)
    current_price = float(df['close'].iloc[-1])
    
    # Get indicators for plotting
    indicators = get_strategy_indicators(df, selected_strategy_name, selected_strategy)
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        signal_color = {
            'long': '🟢',
            'short': '🔴',
            'hold': '🟡'
        }
        st.metric(
            "Current Signal",
            f"{signal_color.get(signal, '⚪')} {signal.upper()}"
        )
    
    with col2:
        st.metric("Current Price", f"${current_price:,.2f}")
    
    with col3:
        st.metric("Symbol", selected_symbol)
    
    with col4:
        st.metric("Timeframe", selected_timeframe)
    
    # Display strategy-specific info
    if isinstance(selected_strategy, RsiStrategy) and 'rsi' in indicators:
        rsi_value = indicators['rsi'].iloc[-1]
        if not pd.isna(rsi_value):
            st.info(f"📊 RSI: {rsi_value:.2f} (Oversold: {selected_strategy.oversold}, Overbought: {selected_strategy.overbought})")
    
    elif isinstance(selected_strategy, BollingerBandStrategy) and 'bb_upper' in indicators:
        upper = indicators['bb_upper'].iloc[-1]
        lower = indicators['bb_lower'].iloc[-1]
        st.info(f"📊 Bollinger Bands - Upper: ${upper:.2f}, Lower: ${lower:.2f}, Price: ${current_price:.2f}")
    
    elif isinstance(selected_strategy, TrendFollowingStrategy) and 'ema_fast' in indicators:
        ema_fast_val = indicators['ema_fast'].iloc[-1]
        ema_slow_val = indicators['ema_slow'].iloc[-1]
        trend = "📈 Bullish" if ema_fast_val > ema_slow_val else "📉 Bearish"
        st.info(f"📊 EMA {selected_strategy.fast_period}: ${ema_fast_val:.2f}, EMA {selected_strategy.slow_period}: ${ema_slow_val:.2f} - {trend}")
    
    st.markdown("---")
    
    # Interactive chart
    st.subheader("📈 Price Chart with Indicators")
    fig = create_candlestick_chart(df, selected_strategy_name, selected_strategy, indicators)
    st.plotly_chart(fig, use_container_width=True)
    
    # Backtesting section
    if run_backtest_btn:
        st.markdown("---")
        st.subheader("📊 Backtesting Results")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
            # Fetch historical data
            status_text.text("Fetching historical data (this may take a minute)...")
            progress_bar.progress(20)
            
            historical_df = fetch_historical_data(selected_symbol, selected_timeframe, days=backtest_days)
            progress_bar.progress(60)
            
            if historical_df is not None and len(historical_df) > 50:
                status_text.text("Running backtest simulation...")
                progress_bar.progress(70)
                # Run backtest
                results = run_backtest(selected_strategy, historical_df, initial_balance, trade_amount)
                
                progress_bar.progress(100)
                status_text.text("Backtest complete!")
                time.sleep(0.5)
                progress_bar.empty()
                status_text.empty()
                
                if 'error' not in results:
                    # Display results
                    col1, col2, col3, col4, col5 = st.columns(5)
                    
                    with col1:
                        st.metric("Total Trades", results['total_trades'])
                    
                    with col2:
                        st.metric("Win Rate", f"{results['win_rate']:.2f}%")
                    
                    with col3:
                        profit_color = "normal" if results['net_profit'] >= 0 else "inverse"
                        st.metric(
                            "Net Profit",
                            f"${results['net_profit']:.2f}",
                            f"{results['net_profit_pct']:.2f}%",
                            delta_color=profit_color
                        )
                    
                    with col4:
                        st.metric("Final Balance", f"${results['final_balance']:.2f}")
                    
                    with col5:
                        st.metric("Max Drawdown", f"{results['max_drawdown']:.2f}%")
                    
                    # Equity curve chart
                    if len(results['equity_curve']) > 0:
                        equity_df = pd.DataFrame({
                            'balance': results['equity_curve'],
                            'index': range(len(results['equity_curve']))
                        })
                        
                        fig_equity = go.Figure()
                        fig_equity.add_trace(go.Scatter(
                            x=equity_df['index'],
                            y=equity_df['balance'],
                            mode='lines',
                            name='Equity Curve',
                            line=dict(color='green', width=2)
                        ))
                        fig_equity.add_hline(
                            y=initial_balance,
                            line_dash="dash",
                            line_color="gray",
                            annotation_text=f"Initial Balance: ${initial_balance:.2f}"
                        )
                        fig_equity.update_layout(
                            title='Equity Curve',
                            xaxis_title='Trade Number',
                            yaxis_title='Balance (USDT)',
                            height=400
                        )
                        st.plotly_chart(fig_equity, use_container_width=True)
                    
                    # Trade details table
                    if results['total_trades'] > 0:
                        st.subheader("Trade History")
                        trades_df = pd.DataFrame(results['trades'])
                        st.dataframe(
                            trades_df[['entry_time', 'exit_time', 'side', 'entry_price', 'exit_price', 'pnl_pct', 'pnl_amount']],
                            use_container_width=True
                        )
                else:
                    st.error(f"Backtest error: {results['error']}")
            else:
                st.error("Could not fetch sufficient historical data for backtesting")
        except Exception as e:
            progress_bar.empty()
            status_text.empty()
            st.error(f"Error during backtest: {str(e)}")
            st.exception(e)
    
    # Auto-refresh option
    st.sidebar.markdown("---")
    auto_refresh = st.sidebar.checkbox("Auto-refresh (30s)", value=False)
    
    if auto_refresh:
        time.sleep(30)
        st.rerun()

else:
    st.error("Could not fetch market data. Please check your internet connection and try again.")

