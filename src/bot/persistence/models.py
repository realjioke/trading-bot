from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, JSON
from sqlalchemy.ext.declarative import declarative_base
import datetime
from ..core.types import Side, OrderType

Base = declarative_base()


class Trade(Base):
    __tablename__ = "trades"
    
    id = Column(Integer, primary_key=True)
    client_order_id = Column(String, unique=True, index=True)
    symbol = Column(String)
    side = Column(Enum(Side))
    order_type = Column(Enum(OrderType))
    quantity = Column(Float)
    price = Column(Float)
    status = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    exchange_data = Column(JSON)  # Raw response from exchange


class Position(Base):
    __tablename__ = "positions"
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String, unique=True)
    quantity = Column(Float)
    entry_price = Column(Float)
    current_price = Column(Float)
    unrealized_pnl = Column(Float)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)


class AccountBalance(Base):
    __tablename__ = "account_balances"
    
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    equity = Column(Float)
    available_balance = Column(Float)
    data = Column(JSON)  # Raw balance data from exchange
