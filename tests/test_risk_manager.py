import pytest
from unittest.mock import AsyncMock, MagicMock
from src.bot.risk.manager import RiskManager
from src.bot.core.types import Signal, Side


@pytest.fixture
def mock_exchange():
    exchange = AsyncMock()
    exchange.get_balance.return_value = {'USDT': 10000.0}
    exchange.get_position.return_value = {'notional': 0}
    return exchange


@pytest.fixture
def risk_manager(mock_exchange):
    return RiskManager(mock_exchange)


@pytest.mark.asyncio
async def test_validate_order_within_limits(risk_manager):
    signal = Signal(
        symbol="BTCUSDT",
        side=Side.BUY,
        strength=1.0,
        timestamp=pd.Timestamp.now()
    )
    
    order = await risk_manager.validate_order(signal, 1.0)
    
    assert order is not None
    assert order.symbol == "BTCUSDT"
    assert order.side == Side.BUY


@pytest.mark.asyncio
async def test_validate_order_exceeds_exposure(risk_manager, mock_exchange):
    mock_exchange.get_position.return_value = {'notional': 5000.0}
    
    signal = Signal(
        symbol="BTCUSDT", 
        side=Side.BUY,
        strength=1.0,
        timestamp=pd.Timestamp.now()
    )
    
    order = await risk_manager.validate_order(signal, 6000.0)
    
    assert order is None
