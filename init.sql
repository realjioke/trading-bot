-- Create tables for the trading bot
CREATE TABLE IF NOT EXISTS trades (
    id SERIAL PRIMARY KEY,
    client_order_id VARCHAR(255) UNIQUE,
    symbol VARCHAR(20),
    side VARCHAR(10),
    order_type VARCHAR(20),
    quantity DECIMAL(20, 8),
    price DECIMAL(20, 8),
    status VARCHAR(20),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    exchange_data JSONB
);

CREATE TABLE IF NOT EXISTS positions (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) UNIQUE,
    quantity DECIMAL(20, 8),
    entry_price DECIMAL(20, 8),
    current_price DECIMAL(20, 8),
    unrealized_pnl DECIMAL(20, 8),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS account_balances (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    equity DECIMAL(20, 8),
    available_balance DECIMAL(20, 8),
    data JSONB
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_trades_client_order_id ON trades(client_order_id);
CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp);
CREATE INDEX IF NOT EXISTS idx_positions_symbol ON positions(symbol);
CREATE INDEX IF NOT EXISTS idx_account_balances_timestamp ON account_balances(timestamp);
