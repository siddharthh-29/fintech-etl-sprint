-- Enable strict foreign key enforcement
PRAGMA foreign_keys = ON;

-- 1. Companies (Master Table)
CREATE TABLE IF NOT EXISTS companies (
    company_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT UNIQUE NOT NULL,
    company_name TEXT,
    sector TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Profit and Loss (P&L)
CREATE TABLE IF NOT EXISTS profit_and_loss (
    pl_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    sales REAL,
    expenses REAL,
    operating_profit REAL,
    net_profit REAL,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    UNIQUE(company_id, year) -- DQ-02: Composite PK equivalent
);

-- 3. Balance Sheet
CREATE TABLE IF NOT EXISTS balance_sheet (
    bs_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    share_capital REAL,
    total_assets REAL,
    total_liabilities REAL,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    UNIQUE(company_id, year)
);

-- 4. Cash Flow
CREATE TABLE IF NOT EXISTS cashflow (
    cf_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    operating_cash_flow REAL,
    investing_cash_flow REAL,
    financing_cash_flow REAL,
    net_cash_flow REAL,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    UNIQUE(company_id, year)
);

-- 5. Stock Prices (Daily/Monthly Data)
CREATE TABLE IF NOT EXISTS stock_prices (
    price_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    open_price REAL,
    close_price REAL,
    high REAL,
    low REAL,
    volume INTEGER,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE
);

-- (For brevity in the setup phase, we start with the 5 core transactional 
-- tables. The remaining supplementary tables like sectors, documents, and 
-- ratios will follow this exact same PK/FK pattern).