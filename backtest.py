"""
Backtesting Engine for Trading Strategies
Fetches 1 year of historical data and runs backtests
"""
import ccxt
import pandas as pd
import time
from datetime import datetime, timedelta
from strategies import TradingStrategy


def fetch_historical_data(symbol, timeframe, days=365):
    """
    Fetch historical OHLCV data for specified number of days
    
    Args:
        symbol: Trading pair (e.g., 'ETH/USDT')
        timeframe: Timeframe (e.g., '15m', '1h', '4h', '1d')
        days: Number of days to fetch (default: 365 for 1 year)
        
    Returns:
        pandas DataFrame with OHLCV data
    """
    exchange = ccxt.binance({
        'enableRateLimit': True,
        'options': {
            'defaultType': 'future',
        }
    })
    
    # Calculate how many candles we need
    # Timeframes: 1m=1440/day, 5m=288/day, 15m=96/day, 1h=24/day, 4h=6/day, 1d=1/day
    timeframe_multipliers = {
        '1m': 1440,
        '5m': 288,
        '15m': 96,
        '30m': 48,
        '1h': 24,
        '2h': 12,
        '4h': 6,
        '6h': 4,
        '12h': 2,
        '1d': 1,
    }
    
    multiplier = timeframe_multipliers.get(timeframe, 96)  # Default to 15m if unknown
    total_candles_needed = days * multiplier
    
    # Exchange limit is usually 1000 candles per request
    limit_per_request = 1000
    
    # Calculate number of requests needed
    num_requests = (total_candles_needed // limit_per_request) + 1
    
    all_data = []
    
    # Calculate start time (days ago from now)
    end_time = datetime.now()
    start_time = end_time - timedelta(days=days)
    since_ms = int(start_time.timestamp() * 1000)
    
    # Progress output - can be captured by caller
    import sys
    print(f"Fetching {days} days of {timeframe} data for {symbol}...", file=sys.stderr)
    print(f"Date range: {start_time.date()} to {end_time.date()}", file=sys.stderr)
    print(f"Estimated {num_requests} requests needed...", file=sys.stderr)
    
    # Fetch data in chunks, going forward in time
    current_since = since_ms
    
    for i in range(num_requests):
        try:
            # Fetch OHLCV data
            ohlcv = exchange.fetch_ohlcv(
                symbol, 
                timeframe, 
                since=current_since, 
                limit=limit_per_request
            )
            
            if not ohlcv or len(ohlcv) == 0:
                break
            
            # Add to our data (avoid duplicates by checking if timestamp already exists)
            existing_timestamps = {row[0] for row in all_data}
            for candle in ohlcv:
                if candle[0] not in existing_timestamps:
                    all_data.append(candle)
            
            # Update since to the timestamp after the last candle we fetched
            if ohlcv:
                last_timestamp = ohlcv[-1][0]
                # Move to next candle (add timeframe duration in milliseconds)
                timeframe_ms = exchange.parse_timeframe(timeframe) * 1000
                current_since = last_timestamp + timeframe_ms
            
            # If we've reached current time or got less than limit, we're done
            if current_since >= int(end_time.timestamp() * 1000):
                break
                
            if len(ohlcv) < limit_per_request:
                break
                
            # Progress update
            if (i + 1) % 5 == 0:
                print(f"  Fetched {len(all_data)} candles...", file=sys.stderr)
                
            # Rate limiting - small delay between requests
            time.sleep(0.1)
                
        except Exception as e:
            print(f"Error fetching data chunk {i+1}: {e}", file=sys.stderr)
            break
    
    if not all_data:
        return None
    
    # Convert to DataFrame
    df = pd.DataFrame(all_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    
    # Remove duplicates and sort by timestamp
    df = df.drop_duplicates(subset=['timestamp']).sort_values('timestamp').reset_index(drop=True)
    
    # Trim to exactly the requested number of days
    if len(df) > 0:
        start_date = df['timestamp'].max() - timedelta(days=days)
        df = df[df['timestamp'] >= start_date].reset_index(drop=True)
    
    import sys
    print(f"✓ Fetched {len(df)} candles", file=sys.stderr)
    print(f"  Date range: {df['timestamp'].min()} to {df['timestamp'].max()}", file=sys.stderr)
    
    return df


def run_backtest(strategy: TradingStrategy, df: pd.DataFrame, initial_balance=1000, trade_amount=100):
    """
    Run backtest on historical data
    
    Args:
        strategy: TradingStrategy instance
        df: DataFrame with OHLCV data
        initial_balance: Starting balance in USDT
        trade_amount: Amount to trade per position in USDT
        
    Returns:
        dict with backtest results
    """
    if df is None or len(df) < 50:
        return {
            'error': 'Insufficient data for backtesting',
            'total_trades': 0,
            'win_rate': 0,
            'net_profit': 0,
            'max_drawdown': 0,
            'final_balance': initial_balance
        }
    
    balance = initial_balance
    position = None  # {'side': 'long'|'short', 'entry_price': float, 'entry_balance': float}
    trades = []
    equity_curve = [balance]
    
    for i in range(50, len(df)):  # Start from 50 to have enough data for indicators
        # Get data up to current point
        current_df = df.iloc[:i+1].copy()
        
        # Calculate signal
        try:
            signal = strategy.calculate_signals(current_df)
            current_price = float(current_df['close'].iloc[-1])
        except Exception as e:
            # Skip if we can't calculate signal (not enough data)
            continue
        
        # Handle position management
        if position is None:
            # No position - check if we should enter
            if signal == 'long' and balance >= trade_amount:
                # Open long position
                position = {
                    'side': 'long',
                    'entry_price': current_price,
                    'entry_balance': balance,
                    'entry_index': i
                }
            elif signal == 'short' and balance >= trade_amount:
                # Open short position
                position = {
                    'side': 'short',
                    'entry_price': current_price,
                    'entry_balance': balance,
                    'entry_index': i
                }
        else:
            # We have a position - check if we should exit
            should_exit = False
            exit_reason = ''
            
            if position['side'] == 'long':
                if signal == 'short' or signal == 'hold':
                    should_exit = True
                    exit_reason = 'Signal changed'
            elif position['side'] == 'short':
                if signal == 'long' or signal == 'hold':
                    should_exit = True
                    exit_reason = 'Signal changed'
            
            if should_exit:
                # Close position
                if position['side'] == 'long':
                    pnl_pct = ((current_price - position['entry_price']) / position['entry_price']) * 100
                else:  # short
                    pnl_pct = ((position['entry_price'] - current_price) / position['entry_price']) * 100
                
                pnl_amount = (trade_amount * pnl_pct) / 100
                balance = position['entry_balance'] + pnl_amount
                
                # Record trade
                trades.append({
                    'entry_price': position['entry_price'],
                    'exit_price': current_price,
                    'side': position['side'],
                    'pnl_pct': pnl_pct,
                    'pnl_amount': pnl_amount,
                    'entry_time': current_df['timestamp'].iloc[position['entry_index']],
                    'exit_time': current_df['timestamp'].iloc[i],
                    'exit_reason': exit_reason
                })
                
                position = None
                equity_curve.append(balance)
        
        # Update equity curve even if no trade
        if position is None:
            equity_curve.append(balance)
        else:
            # Mark-to-market the position
            if position['side'] == 'long':
                pnl_pct = ((current_price - position['entry_price']) / position['entry_price']) * 100
            else:
                pnl_pct = ((position['entry_price'] - current_price) / position['entry_price']) * 100
            pnl_amount = (trade_amount * pnl_pct) / 100
            equity_curve.append(position['entry_balance'] + pnl_amount)
    
    # Close any open position at the end
    if position is not None:
        final_price = float(df['close'].iloc[-1])
        if position['side'] == 'long':
            pnl_pct = ((final_price - position['entry_price']) / position['entry_price']) * 100
        else:
            pnl_pct = ((position['entry_price'] - final_price) / position['entry_price']) * 100
        
        pnl_amount = (trade_amount * pnl_pct) / 100
        balance = position['entry_balance'] + pnl_amount
        
        trades.append({
            'entry_price': position['entry_price'],
            'exit_price': final_price,
            'side': position['side'],
            'pnl_pct': pnl_pct,
            'pnl_amount': pnl_amount,
            'entry_time': df['timestamp'].iloc[position['entry_index']],
            'exit_time': df['timestamp'].iloc[-1],
            'exit_reason': 'End of data'
        })
        equity_curve.append(balance)
    
    # Calculate metrics
    total_trades = len(trades)
    winning_trades = [t for t in trades if t['pnl_amount'] > 0]
    losing_trades = [t for t in trades if t['pnl_amount'] < 0]
    
    win_rate = (len(winning_trades) / total_trades * 100) if total_trades > 0 else 0
    net_profit = balance - initial_balance
    
    # Calculate max drawdown
    equity_series = pd.Series(equity_curve)
    running_max = equity_series.expanding().max()
    drawdown = (equity_series - running_max) / running_max * 100
    max_drawdown = abs(drawdown.min()) if len(drawdown) > 0 else 0
    
    return {
        'total_trades': total_trades,
        'winning_trades': len(winning_trades),
        'losing_trades': len(losing_trades),
        'win_rate': win_rate,
        'net_profit': net_profit,
        'net_profit_pct': (net_profit / initial_balance * 100) if initial_balance > 0 else 0,
        'max_drawdown': max_drawdown,
        'final_balance': balance,
        'initial_balance': initial_balance,
        'trades': trades,
        'equity_curve': equity_curve
    }

