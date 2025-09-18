import pandas as pd
import numpy as np
from src.bot.strategies.base import EMACrossoverStrategy


def run_backtest(data: pd.DataFrame, initial_balance: float = 10000.0):
    """Run backtest on historical data."""
    strategy = EMACrossoverStrategy("BTCUSDT", "1m")
    strategy.data = data.copy()
    
    # Calculate indicators
    strategy.data = strategy.calculate_indicators(strategy.data)
    
    # Generate signals
    signals = []
    for i in range(len(strategy.data)):
        if i < strategy.slow_period:
            continue
            
        row = strategy.data.iloc[i].to_dict()
        signal = strategy.generate_signal(row)
        if signal:
            signals.append({
                'timestamp': strategy.data.iloc[i]['timestamp'],
                'signal': signal.side.value,
                'price': row['close']
            })
    
    # Simulate trades
    balance = initial_balance
    position = 0
    trades = []
    equity_curve = []
    
    for signal in signals:
        if signal['signal'] == 'BUY' and position == 0:
            # Buy signal
            position = balance / signal['price']
            balance = 0
            trades.append({
                'type': 'BUY',
                'price': signal['price'],
                'timestamp': signal['timestamp']
            })
        elif signal['signal'] == 'SELL' and position > 0:
            # Sell signal
            balance = position * signal['price']
            position = 0
            trades.append({
                'type': 'SELL', 
                'price': signal['price'],
                'timestamp': signal['timestamp']
            })
            
        # Record equity curve
        equity = balance + (position * signal['price'] if position > 0 else 0)
        equity_curve.append(equity)
    
    # Calculate performance metrics
    equity_curve = pd.Series(equity_curve)
    returns = equity_curve.pct_change().dropna()
    
    performance = {
        'final_equity': equity_curve.iloc[-1],
        'total_return': (equity_curve.iloc[-1] / initial_balance) - 1,
        'sharpe_ratio': (returns.mean() / returns.std()) * np.sqrt(365*24*60),
        'max_drawdown': (equity_curve / equity_curve.cummax() - 1).min(),
        'number_of_trades': len(trades)
    }
    
    return equity_curve, trades, performance
