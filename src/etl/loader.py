import os
import pandas as pd
from dotenv import load_dotenv
from normaliser import normalize_year, normalize_ticker

# Load environment variables from Day 1
load_dotenv()
RAW_DATA_DIR = os.getenv("RAW_DATA_DIR", "data/raw")

def load_and_clean_excel(file_path: str) -> pd.DataFrame:
    """
    Reads a raw Excel file and applies the normalisation functions.
    """
    print(f"Loading {file_path}...")
    try:
        df = pd.read_excel(file_path)
        
        # Apply normalisation if expected columns exist
        if 'Ticker' in df.columns:
            df['Ticker'] = df['Ticker'].apply(normalize_ticker)
            print(" - Normalized Tickers")
            
        if 'Year' in df.columns:
            df['Year'] = df['Year'].apply(normalize_year)
            print(" - Normalized Years")
            
        return df
        
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    print("ETL Loader Initialized.")
    # Tomorrow (Day 3 & 4) we will iterate through the 12 files in RAW_DATA_DIR here.