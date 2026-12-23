import yfinance as yf
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

COUNTRY_ETFS = {
    "INDA": {"name": "India", "region": "Asia-Pacific", "type": "Emerging"},
    "ARGT": {"name": "Argentina", "region": "Latin America", "type": "Emerging"},
    "EWW": {"name": "Mexico", "region": "Latin America", "type": "Emerging"},
    "EWG": {"name": "Germany", "region": "Europe", "type": "Developed"},
    "ECH": {"name": "Chile", "region": "Latin America", "type": "Emerging"},
    "EWL": {"name": "Switzerland", "region": "Europe", "type": "Developed"},
    "EWS": {"name": "Singapore", "region": "Asia-Pacific", "type": "Developed"},
    "EWD": {"name": "Sweden", "region": "Europe", "type": "Developed"},
    "SPY": {"name": "United States", "region": "North America", "type": "Developed"},
    "EWJ": {"name": "Japan", "region": "Asia-Pacific", "type": "Developed"},
    "EWU": {"name": "United Kingdom", "region": "Europe", "type": "Developed"},
    "EWQ": {"name": "France", "region": "Europe", "type": "Developed"},
    "EWC": {"name": "Canada", "region": "North America", "type": "Developed"},
    "EWA": {"name": "Australia", "region": "Asia-Pacific", "type": "Developed"},
    "MCHI": {"name": "China", "region": "Asia-Pacific", "type": "Emerging"},
    "EWY": {"name": "South Korea", "region": "Asia-Pacific", "type": "Emerging"},
}

INDUSTRY_ETFS = {
    "XLK": "Technology Sector",
    "XLV": "Health Care Sector",
    "XLY": "Consumer Discretionary Sector",
    "XLP": "Consumer Staples Sector",
    "XLE": "Energy Sector",
    "XLF": "Financials Sector",
    "XLI": "Industrials Sector",
    "XLU": "Utilities Sector",
    "XLB": "Materials Sector",
    "XLRE": "Real Estate Sector",
    "XLC": "Communication Services",
    "SOXX": "Semiconductors Industry",
    "ITA": "US Aerospace & Defense Industry",
    "XAR": "S&P Aerospace & Defense Industry",
    "MADE": "Manufacturing & Industrials",
    "CARZ": "Global Auto Industry",
}

def fetch_historical_full(ticker_dict):
    tickers = list(ticker_dict.keys())
    start_year = datetime.now().year - 30
    data = yf.download(tickers, start=f"{start_year}-01-01", progress=False, auto_adjust=True)
    
    if isinstance(data.columns, pd.MultiIndex):
        level_0 = data.columns.get_level_values(0)
        df = data["Close"] if "Close" in level_0 else (data["Adj Close"] if "Adj Close" in level_0 else data)
    else:
        df = data["Close"] if "Close" in data.columns else (data["Adj Close"] if "Adj Close" in data.columns else data)

    try:
        annual_df = df.resample("YE").last()
    except Exception:
        annual_df = df.resample("Y").last()
        
    annual_returns = annual_df.pct_change() * 100
    
    records = {}
    for year_dt, row in annual_returns.iterrows():
        year_str = str(year_dt.year)
        records[year_str] = {}
        for symbol in tickers:
            val = row.get(symbol)
            if pd.notna(val):
                records[year_str][symbol] = round(float(val), 2)
    return records

def update_current_year(ticker_dict, existing_returns):
    current_year = datetime.now().year
    tickers = list(ticker_dict.keys())
    
    data = yf.download(tickers, start=f"{current_year}-01-01", progress=False, auto_adjust=True)
    
    if isinstance(data.columns, pd.MultiIndex):
        level_0 = data.columns.get_level_values(0)
        df = data["Close"] if "Close" in level_0 else (data["Adj Close"] if "Adj Close" in level_0 else data)
    else:
        df = data["Close"] if "Close" in data.columns else (data["Adj Close"] if "Adj Close" in data.columns else data)
        
    ytd_returns = {}
    for symbol in tickers:
        if symbol in df.columns:
            series = df[symbol].dropna()
            if len(series) >= 2:
                first_price = series.iloc[0]
                latest_price = series.iloc[-1]
                pct_change = ((latest_price - first_price) / first_price) * 100
                ytd_returns[symbol] = round(float(pct_change), 2)
                
    existing_returns[str(current_year)] = ytd_returns
    return existing_returns

def main():
    print("Performing incremental daily update...")
    
    if os.path.exists("data.json"):
        with open("data.json", "r") as f:
            dataset = json.load(f)
    else:
        print("data.json not found — initializing full 30-year historical dataset.")
        dataset = {
            "country_meta": COUNTRY_ETFS,
            "industry_meta": INDUSTRY_ETFS,
            "country_returns": fetch_historical_full(COUNTRY_ETFS),
            "industry_returns": fetch_historical_full(INDUSTRY_ETFS)
        }
        
    dataset["country_returns"] = update_current_year(COUNTRY_ETFS, dataset.get("country_returns", {}))
    dataset["industry_returns"] = update_current_year(INDUSTRY_ETFS, dataset.get("industry_returns", {}))
    dataset["last_updated"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    
    with open("data.json", "w") as f:
        json.dump(dataset, f, indent=2)
    print("Dataset successfully updated!")

if __name__ == "__main__":
    main()
