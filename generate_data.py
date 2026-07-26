import pandas as pd
import os

os.makedirs('data/raw', exist_ok=True)

# Generate Companies
pd.DataFrame({
    'Ticker': ['RELIANCE', 'TCS', 'HDFCBANK'], 
    'Company Name': ['Reliance Industries', 'Tata Consultancy', 'HDFC Bank'], 
    'Sector': ['Energy', 'IT', 'Finance']
}).to_excel('data/raw/companies.xlsx', index=False)

# Generate P&L
pd.DataFrame({
    'Ticker': ['RELIANCE', 'TCS', 'HDFCBANK'], 
    'Year': ['FY23', 'FY23', 'FY23'], 
    'Sales': [850000, 225000, 115000], 
    'Operating Profit': [150000, 55000, 85000], 
    'Net Profit': [73000, 42000, 45000]
}).to_excel('data/raw/profit_and_loss.xlsx', index=False)

# Generate Balance Sheet
pd.DataFrame({
    'Ticker': ['RELIANCE', 'TCS', 'HDFCBANK'], 
    'Year': ['FY23', 'FY23', 'FY23'], 
    'Total Assets': [1600000, 140000, 2400000], 
    'Total Liabilities': [800000, 40000, 2100000], 
    'Share Capital': [6700, 360, 550]
}).to_excel('data/raw/balance_sheet.xlsx', index=False)

print("Dummy Excel files created in data/raw!")
