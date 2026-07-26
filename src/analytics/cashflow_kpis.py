import pandas as pd

def compute_free_cash_flow(cfo, cfi):
    if pd.isna(cfo) or pd.isna(cfi):
        return None
    return cfo + cfi

def compute_cfo_quality(cfo_series, pat_series):
    valid_df = pd.DataFrame({'cfo': cfo_series, 'pat': pat_series}).dropna()
    if len(valid_df) == 0:
        return None, "No Data"
        
    if (valid_df['pat'] == 0).any():
        return None, "Zero PAT"
        
    ratios = valid_df['cfo'] / valid_df['pat']
    avg_ratio = ratios.mean()
    
    if avg_ratio > 1.0:
        quality = "High Quality"
    elif 0.5 <= avg_ratio <= 1.0:
        quality = "Moderate"
    else:
        quality = "Accrual Risk"
        
    return avg_ratio, quality

def compute_capex_intensity(cfi, sales):
    if pd.isna(cfi) or sales == 0 or pd.isna(sales):
        return None, "Unknown"
        
    capex = abs(cfi)
    intensity = (capex / sales) * 100
    
    if intensity < 3.0:
        label = "Asset Light"
    elif 3.0 <= intensity <= 8.0:
        label = "Moderate"
    else:
        label = "Capital Intensive"
        
    return intensity, label

def classify_capital_allocation(cfo, cfi, cff, cfo_pat_ratio=None):
    cfo_sign = "+" if cfo >= 0 else "-"
    cfi_sign = "+" if cfi >= 0 else "-"
    cff_sign = "+" if cff >= 0 else "-"
    
    pattern = (cfo_sign, cfi_sign, cff_sign)
    
    pattern_map = {
        ("+", "-", "-"): "Shareholder Returns" if (cfo_pat_ratio and cfo_pat_ratio > 1.0) else "Reinvestor",
        ("+", "+", "-"): "Liquidating Assets",
        ("-", "+", "+"): "Distress Signal",
        ("-", "-", "+"): "Growth Funded by Debt",
        ("+", "+", "+"): "Cash Accumulator",
        ("-", "-", "-"): "Pre-Revenue",
        ("+", "-", "+"): "Mixed",
        ("-", "+", "-"): "Mixed"
    }
    
    label = pattern_map.get(pattern, "Mixed")
    return cfo_sign, cfi_sign, cff_sign, label