import asyncio
import logging
from typing import Dict, Optional
from ..core.config import settings
from ..exchanges.adapters import BinanceFuturesAdapter
from ..strategies.base import EMACrossoverStrategy
from ..risk.manager import RiskManager
from ..core.types import Signal, Order


class TradingBot:
    """Main trading bot class."""
    
    def __init__(self):
        self.exchange = BinanceFuturesAdapter()
        self.strategy = EMACrossoverStrategy(settings.SYMBOL, settings.TIMEFRAME)
        self.risk_manager = RiskManager(self.exchange)
        self.is_running = False
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """Initialize bot components."""
        await self.exchange.connect()
        
        # Load historical data for strategy
        historical_data = await self.exchange.get_klines(
            settings.SYMBOL, settings.TIMEFRAME, limit=100
        )
        self.strategy.data = historical_data
        
        self.logger.info("Trading bot initialized")
        
    async def start(self):
        """Start the trading bot."""
        self.is_running = True
        self.logger.info("Starting trading bot")
        
        # Start market data stream
        asyncio.create_task(self._market_data_loop())
        
        while self.is_running:
            await asyncio.sleep(1)
            
    async def stop(self):
        """Stop the trading bot."""
        self.is_running = False
        await self.exchange.disconnect()
        self.logger.info("Trading bot stopped")
        
    async def _market_data_loop(self):
        """Process market data and generate signals."""
        async def kline_callback(data: Dict):
            await self._process_market_data(data)
            
        await self.exchange.stream_klines(
            settings.SYMBOL, settings.TIMEFRAME, kline_callback
        )
        
    async def _process_market_data(self, data: Dict):
        """Process new market data."""
        try:
            # Generate signal from strategy
            signal = await self.strategy.generate_signal(data)
            if not signal:
                return
                
            self.logger.info(f"Generated signal: {signal}")
            
            # Validate with risk manager
            order = await self.risk_manager.validate_order(signal, proposed_quantity=1.0)
            if not order:
                self.logger.warning("Order rejected by risk manager")
                return
                
            # Place order
            await self._place_order(order)
            
        except Exception as e:
            self.logger.error(f"Error processing market data: {e}")
            
    async def _place_order(self, order: Order):
        """Place order through exchange."""
        try:
            result = await self.exchange.place_order(
                symbol=order.symbol,
                side=order.side.value,
                order_type=order.order_type,
                quantity=order.quantity,
                client_order_id=order.client_order_id
            )
            self.logger.info(f"Order placed: {result}")
            
            # Record trade in database
            await self._record_trade(order, result)
            
        except Exception as e:
            self.logger.error(f"Error placing order: {e}")
            
    async def _record_trade(self, order: Order, result: Dict):
        """Record trade in database."""
        # Implementation would use SQLAlchemy to persist trade data
        pass
