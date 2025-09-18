# File: src/bot/risk/manager.py
from typing import Dict, Optional
from ..core.types import Signal, Order
from ..core.config import settings


class RiskManager:
    """Manages trading risk and validates orders."""
    
    def __init__(self, exchange_adapter):
        self.exchange = exchange_adapter
        self.max_exposure = settings.MAX_EXPOSURE_PER_SYMBOL
        self.max_leverage = settings.MAX_LEVERAGE
        self.drawdown_limit = settings.CIRCUIT_BREAKER_DRAWDOWN
        self.equity_high_watermark = 0
        self.current_drawdown = 0
        
    async def validate_order(self, signal: Signal, proposed_quantity: float) -> Optional[Order]:
        """Validate order against risk rules."""
        # Check circuit breaker
        if await self._check_circuit_breaker():
            return None
            
        # Check symbol exposure
        if not await self._check_symbol_exposure(signal.symbol, proposed_quantity):
            return None
            
        # Check leverage
        if not await self._check_leverage(signal.symbol, proposed_quantity):
            return None
            
        # Create order with risk-adjusted quantity
        adjusted_quantity = await self._calculate_position_size(signal, proposed_quantity)
        
        return Order(
            symbol=signal.symbol,
            side=signal.side,
            quantity=adjusted_quantity,
            order_type="LIMIT",  # Will be adjusted based on market conditions
            client_order_id=f"{signal.symbol}_{signal.timestamp.timestamp()}"
        )
        
    async def _check_circuit_breaker(self) -> bool:
        """Check if circuit breaker should trigger."""
        balance = await self.exchange.get_balance()
        equity = sum(balance.values())
        
        # Update high watermark
        if equity > self.equity_high_watermark:
            self.equity_high_watermark = equity
            
        # Calculate drawdown
        self.current_drawdown = (self.equity_high_watermark - equity) / self.equity_high_watermark
        
        return self.current_drawdown >= self.drawdown_limit
        
    async def _check_symbol_exposure(self, symbol: str, quantity: float) -> bool:
        """Check if order exceeds symbol exposure limits."""
        position = await self.exchange.get_position(symbol)
        current_exposure = abs(position.get('notional', 0))
        
        balance = await self.exchange.get_balance()
        total_equity = sum(balance.values())
        
        proposed_exposure = quantity  # Simplified
        new_total_exposure = current_exposure + proposed_exposure
        
        return new_total_exposure <= total_equity * self.max_exposure
        
    async def _check_leverage(self, symbol: str, quantity: float) -> bool:
        """Check if order exceeds leverage limits."""
        position = await self.exchange.get_position(symbol)
        current_notional = abs(position.get('notional', 0))
        
        balance = await self.exchange.get_balance()
        total_equity = sum(balance.values())
        
        proposed_notional = quantity  # Simplified
