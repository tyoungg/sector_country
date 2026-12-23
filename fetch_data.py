import yfinance as yf
import pandas as pd
import numpy as np
import json
from datetime import datetime

COUNTRY_ETFS = {
    'INDA': {'name': 'India', 'region': 'Asia-Pacific', 'type': 'Emerging'},
    'ARGT': {'name': 'Argentina', 'region': 'Latin America', 'type': 'Emerging'},
    'EWW': {'name': 'Mexico', 'region': 'Latin America', 'type': 'Emerging'},
    'EWG': {'name': 'Germany', 'region': 'Europe', 'type': 'Developed'},
    'ECH': {'name': 'Chile', 'region': 'Latin America', 'type': 'Emerging'},
    'EWL': {'name': 'Switzerland', 'region': 'Europe', 'type': 'Developed'},
    'EWS': {'name': 'Singapore', 'region': 'Asia-Pacific', 'type': 'Developed'},
    'EWD': {'name': 'Sweden', 'region': 'Europe', 'type': 'Developed'},
    'SPY': {'name': 'United States', 'region': 'North America', 'type': 'Developed'},
    'EWJ': {'name': 'Japan', 'region': 'Asia-Pacific', 'type': 'Developed'},
    'EWU': {'name': 'United Kingdom', 'region': 'Europe', 'type': 'Developed'},
    'EWQ': {'name': 'France', 'region': 'Europe', 'type': 'Developed'},
    'EWC': {'name': 'Canada', 'region': 'North America', 'type': 'Developed'},
    'EWA': {'name': 'Australia', 'region': 'Asia-Pacific', 'type': 'Developed'},
    'MCHI': {'name': 'China', 'region': 'Asia-Pacific', 'type': 'Emerging'},
    'EWY': {'name': 'South Korea', 'region': 'Asia-Pacific', 'type': 'Emerging'},
}

INDUSTRY_ETFS = {
    'XLK': 'Technology Sector',
    'XLV': 'Health Care Sector',
    'XLY': 'Consumer Discretionary Sector',
    'XLP': 'Consumer Staples Sector',
    'XLE': 'Energy Sector',
    'XLF': 'Financials Sector',
    'XLI': 'Industrials Sector',
    'XLU': 'Utilities Sector',
    'XLB': 'Materials Sector',
    'XLRE': 'Real Estate Sector',
    'XLC': 'Communication Services',
    'SOXX': 'Semiconductors Industry',
    'ITA': 'US Aerospace & Defense Industry',
    'XAR': 'S&P Aerospace & Defense Industry',
    'MADE': 'Manufacturing & Industrials',
    'CARZ': 'Global Auto Industry',
}

def fetch_annual_returns(ticker_dict):
    tickers = list(ticker_dict.keys())
    start_year = datetime.now().year - 30
    df = yf.download(tickers, start=f'{start_year}-01-01', progress=False)['Adj Close']
    annual_df = df.resample('YE').last()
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

def main():
    print('Fetching historical market data...')
    country_returns = fetch_annual_returns(COUNTRY_ETFS)
    industry_returns = fetch_annual_returns(INDUSTRY_ETFS)
    dataset = {
        'last_updated': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
        'country_meta': COUNTRY_ETFS,
        'industry_meta': INDUSTRY_ETFS,
        'country_returns': country_returns,
        'industry_returns': industry_returns
    }
    with open('data.json', 'w') as f:
        json.dump(dataset, f, indent=2)
    print('Successfully updated data.json!')

if __name__ == '__main__':
    main()
