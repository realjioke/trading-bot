# File: src/bot/exchanges/adapters.py
import abc
import asyncio
import uuid
from typing import Dict, List, Optional
import ccxt.async_support as ccxt
from ccxt import BaseError, NetworkError
import pandas as pd
from ..core.config import settings


class ExchangeAdapter(abc.ABC):
    """Abstract base class for exchange adapters."""
    
    @abc.abstractmethod
    async def connect(self):
        pass
    
    @abc.abstractmethod
    async def disconnect(self):
        pass
    
    @abc.abstractmethod
    async def get_balance(self) -> Dict[str, float]:
        pass
    
    @abc.abstractmethod
    async def get_position(self, symbol: str) -> Dict:
        pass
    
    @abc.abstractmethod
    async def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        client_order_id: Optional[str] = None
    ) -> Dict:
        pass
    
    @abc.abstractmethod
    async def cancel_order(self, symbol: str, order_id: str) -> Dict:
        pass
    
    @abc.abstractmethod
    async def get_klines(
        self, 
        symbol: str, 
        timeframe: str, 
        limit: int = 500
    ) -> pd.DataFrame:
        pass
    
    @abc.abstractmethod
    async def stream_klines(self, symbol: str, timeframe: str, callback):
        pass


class BinanceFuturesAdapter(ExchangeAdapter):
    """Binance USDT-M Futures adapter using CCXT."""
    
    def __init__(self):
        self.exchange = None
        self.websocket = None
        self.is_connected = False
        
    async def connect(self):
        """Initialize the exchange connection."""
        config = {
            'apiKey': settings.BINANCE_API_KEY,
            'secret': settings.BINANCE_API_SECRET,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',
                'adjustForTimeDifference': True,
            }
        }
        
        if settings.MODE == Mode.PAPER or settings.BINANCE_TESTNET:
            config['options']['testnet'] = True
            
        self.exchange = getattr(ccxt, 'binance')(config)
        self.is_connected = True
        
    async def disconnect(self):
        """Close the exchange connection."""
        if self.exchange:
            await self.exchange.close()
        self.is_connected = False
        
    async def get_balance(self) -> Dict[str, float]:
        """Get account balance."""
        try:
            balance = await self.exchange.fetch_balance()
            return {asset: info['free'] for asset, info in balance['total'].items() 
                    if info['free'] > 0}
        except BaseError as e:
            raise Exception(f"Error fetching balance: {str(e)}")
            
    async def get_position(self, symbol: str) -> Dict:
        """Get current position for symbol."""
        try:
            positions = await self.exchange.fetch_positions([symbol])
            return next((p for p in positions if p['symbol'] == symbol), {})
        except BaseError as e:
            raise Exception(f"Error fetching position: {str(e)}")
            
    async def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        client_order_id: Optional[str] = None
    ) -> Dict:
        """Place an order with idempotency support."""
        if not client_order_id:
            client_order_id = str(uuid.uuid4())
            
        params = {'newClientOrderId': client_order_id}
        
        try:
            order = await self.exchange.create_order(
                symbol=symbol,
                type=order_type,
                side=side,
                amount=quantity,
                price=price,
                params=params
            )
            return order
        except BaseError as e:
            raise Exception(f"Error placing order: {str(e)}")
            
    async def cancel_order(self, symbol: str, order_id: str) -> Dict:
        """Cancel an order."""
        try:
            return await self.exchange.cancel_order(order_id, symbol)
        except BaseError as e:
            raise Exception(f"Error canceling order: {str(e)}")
            
    async def get_klines(
        self, 
        symbol: str, 
        timeframe: str, 
        limit: int = 500
    ) -> pd.DataFrame:
        """Get historical klines data."""
        try:
            ohlcv = await self.exchange.fetch_ohlcv(
                symbol, timeframe, limit=limit
            )
            df = pd.DataFrame(
                ohlcv, 
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except BaseError as e:
            raise Exception(f"Error fetching klines: {str(e)}")
            
    async def stream_klines(self, symbol: str, timeframe: str, callback):
        """WebSocket stream for klines (simplified implementation)."""
        # In production, implement with websockets library or Binance WebSocket
        while self.is_connected:
            try:
                klines = await self.get_klines(symbol, timeframe, limit=1)
                await callback(klines.iloc[-1].to_dict())
                await asyncio.sleep(60)  # Wait for next minute
            except Exception as e:
                print(f"Error in kline stream: {e}")
                await asyncio.sleep(5)
