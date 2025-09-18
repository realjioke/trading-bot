import os
from enum import Enum
from typing import Optional
from pydantic import BaseSettings, AnyUrl, validator


class Mode(str, Enum):
    PAPER = "paper"
    LIVE = "live"


class Settings(BaseSettings):
    # Mode and Exchange
    MODE: Mode = Mode.PAPER
    EXCHANGE: str = "binance"
    
    # Binance API Keys
    BINANCE_API_KEY: Optional[str] = None
    BINANCE_API_SECRET: Optional[str] = None
    BINANCE_TESTNET: bool = True
    
    # Database
    DATABASE_URL: AnyUrl = "postgresql+asyncpg://postgres:postgres@localhost:5432/trading_bot"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Risk Management
    MAX_EXPOSURE_PER_SYMBOL: float = 0.1  # 10% of equity
    MAX_LEVERAGE: int = 10
    CIRCUIT_BREAKER_DRAWDOWN: float = 0.2  # 20% drawdown stops trading
    
    # Strategy
    SYMBOL: str = "BTCUSDT"
    TIMEFRAME: str = "1m"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
