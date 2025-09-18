# File: src/bot/strategies/base.py
import abc
from typing import Dict, Optional
import pandas as pd
from ..core.types import Signal, Side


class TradingStrategy(abc.ABC):
    """Abstract base class for trading strategies."""
    
    def __init__(self, symbol: str, timeframe: str):
        self.symbol = symbol
        self.timeframe = timeframe
        self.data = pd.DataFrame()
        
    @abc.abstractmethod
    async def generate_signal(self, data: Dict) -> Optional[Signal]:
        """Generate trading signal from market data."""
        pass
    
    @abc.abstractmethod
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators."""
        pass


class EMACrossoverStrategy(TradingStrategy):
    """EMA Crossover strategy (9/21 period)."""
    
    def __init__(self, symbol: str, timeframe: str):
        super().__init__(symbol, timeframe)
        self.fast_period = 9
        self.slow_period = 21
        self.prev_signal = None
        
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate EMA indicators."""
        df = data.copy()
        df['ema_fast'] = df['close'].ewm(span=self.fast_period, adjust=False).mean()
        df['ema_slow'] = df['close'].ewm(span=self.slow_period, adjust=False).mean()
        return df
        
    async def generate_signal(self, data: Dict) -> Optional[Signal]:
        """Generate signal based on EMA crossover."""
        # Add new data point
        new_row = pd.DataFrame([{
            'timestamp': pd.to_datetime(data['timestamp']),
            'open': data['open'],
            'high': data['high'],
            'low': data['low'],
            'close': data['close'],
            'volume': data['volume']
        }])
        
        self.data = pd.concat([self.data, new_row], ignore_index=True).tail(1000)
        
        # Calculate indicators
        self.data = self.calculate_indicators(self.data)
        
        if len(self.data) < self.slow_period:
            return None
            
        # Get current and previous values
        current_fast = self.data['ema_fast'].iloc[-1]
        current_slow = self.data['ema_slow'].iloc[-1]
        prev_fast = self.data['ema_fast'].iloc[-2]
        prev_slow = self.data['ema_slow'].iloc[-2]
        
        # Check for crossover
        signal = None
        if prev_fast <= prev_slow and current_fast > current_slow:
            signal = Signal(
                symbol=self.symbol,
                side=Side.BUY,
                strength=abs(current_fast - current_slow),
                timestamp=pd.Timestamp.now()
            )
        elif prev_fast >= prev_slow and current_fast < current_slow:
            signal = Signal(
                symbol=self.symbol,
                side=Side.SELL, 
                strength=abs(current_fast - current_slow),
                timestamp=pd.Timestamp.now()
            )
            
        self.prev_signal = signal
        return signal
