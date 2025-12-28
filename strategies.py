"""
Trading Strategy Base Class and Implementations
"""
import pandas as pd
import pandas_ta as ta


class TradingStrategy:
    """Base class for all trading strategies"""
    
    def __init__(self, name):
        self.name = name
    
    def calculate_signals(self, df):
        """
        Calculate trading signals based on market data
        
        Args:
            df: pandas DataFrame with OHLCV data
            
        Returns:
            str: 'long', 'short', or 'hold'
        """
        raise NotImplementedError("Subclasses must implement calculate_signals method")
    
    def prepare_data(self, df):
        """
        Prepare and validate DataFrame
        Ensure DataFrame has required columns
        """
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        if not all(col in df.columns for col in required_columns):
            raise ValueError(f"DataFrame must contain columns: {required_columns}")
        return df.copy()


class RsiStrategy(TradingStrategy):
    """
    RSI Strategy: Long if RSI < 30, Short if RSI > 70
    """
    
    def __init__(self, rsi_period=14, oversold=30, overbought=70):
        super().__init__("RSI Strategy")
        self.rsi_period = rsi_period
        self.oversold = oversold
        self.overbought = overbought
    
    def calculate_signals(self, df):
        """
        Calculate RSI-based signals
        Returns 'long' if RSI < 30, 'short' if RSI > 70, 'hold' otherwise
        """
        df = self.prepare_data(df)
        
        # Calculate RSI
        df['rsi'] = ta.rsi(df['close'], length=self.rsi_period)
        
        # Get the latest RSI value
        latest_rsi = df['rsi'].iloc[-1]
        
        # Generate signals
        if pd.isna(latest_rsi):
            return 'hold'
        
        if latest_rsi < self.oversold:
            return 'long'
        elif latest_rsi > self.overbought:
            return 'short'
        else:
            return 'hold'


class BollingerBandStrategy(TradingStrategy):
    """
    Mean Reversion Strategy using Bollinger Bands
    Long if Price < Lower Bollinger Band, Short if Price > Upper Bollinger Band
    """
    
    def __init__(self, period=20, std_dev=2):
        super().__init__("Bollinger Bands Strategy")
        self.period = period
        self.std_dev = std_dev
    
    def calculate_signals(self, df):
        """
        Calculate Bollinger Bands-based signals
        Returns 'long' if price < lower band, 'short' if price > upper band
        """
        df = self.prepare_data(df)
        
        # Calculate Bollinger Bands
        bbands = ta.bbands(df['close'], length=self.period, std=self.std_dev)
        
        # Extract bands (pandas_ta returns a DataFrame)
        # Column names are typically BBU_period_std, BBM_period_std, BBL_period_std
        # Access by column name pattern or by index
        if isinstance(bbands, pd.DataFrame) and len(bbands.columns) >= 3:
            # Get columns by position (0=upper, 1=middle, 2=lower) or by name
            upper_col = [col for col in bbands.columns if 'BBU' in str(col).upper()]
            lower_col = [col for col in bbands.columns if 'BBL' in str(col).upper()]
            
            if upper_col and lower_col:
                df['bb_upper'] = bbands[upper_col[0]]
                df['bb_lower'] = bbands[lower_col[0]]
            else:
                # Fallback to index-based access
                df['bb_upper'] = bbands.iloc[:, 0]
                df['bb_lower'] = bbands.iloc[:, 2]
        else:
            return 'hold'
        
        # Get latest values
        latest_close = df['close'].iloc[-1]
        latest_lower = df['bb_lower'].iloc[-1]
        latest_upper = df['bb_upper'].iloc[-1]
        
        # Generate signals
        if pd.isna(latest_lower) or pd.isna(latest_upper):
            return 'hold'
        
        if latest_close < latest_lower:
            return 'long'
        elif latest_close > latest_upper:
            return 'short'
        else:
            return 'hold'


class TrendFollowingStrategy(TradingStrategy):
    """
    Trend Following Strategy using EMA crossovers
    Long when EMA 50 crosses above EMA 200, Short when EMA 50 crosses below EMA 200
    """
    
    def __init__(self, fast_period=50, slow_period=200):
        super().__init__("Trend Following Strategy")
        self.fast_period = fast_period
        self.slow_period = slow_period
    
    def calculate_signals(self, df):
        """
        Calculate EMA crossover signals
        Returns 'long' on golden cross, 'short' on death cross, 'hold' otherwise
        """
        df = self.prepare_data(df)
        
        # Calculate EMAs
        df['ema_fast'] = ta.ema(df['close'], length=self.fast_period)
        df['ema_slow'] = ta.ema(df['close'], length=self.slow_period)
        
        # Get latest and previous values for crossover detection
        latest_fast = df['ema_fast'].iloc[-1]
        latest_slow = df['ema_slow'].iloc[-1]
        prev_fast = df['ema_fast'].iloc[-2] if len(df) > 1 else latest_fast
        prev_slow = df['ema_slow'].iloc[-2] if len(df) > 1 else latest_slow
        
        # Check for crossovers
        if pd.isna(latest_fast) or pd.isna(latest_slow):
            return 'hold'
        
        # Golden cross: fast EMA crosses above slow EMA
        if prev_fast <= prev_slow and latest_fast > latest_slow:
            return 'long'
        # Death cross: fast EMA crosses below slow EMA
        elif prev_fast >= prev_slow and latest_fast < latest_slow:
            return 'short'
        else:
            return 'hold'

