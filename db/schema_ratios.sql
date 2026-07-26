-- Enable strict foreign key enforcement
PRAGMA foreign_keys = ON;

-- Financial Ratios Table
CREATE TABLE IF NOT EXISTS financial_ratios (
    ratio_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    
    -- Calculated Metrics
    opm REAL,
    npm REAL,
    roa REAL,
    roe REAL,
    debt_to_equity REAL,
    
    -- Foreign Key mapping back to our Master Companies table
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    UNIQUE(company_id, year) -- Ensure we only have one set of ratios per company per year
);