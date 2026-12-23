# 📈 30-Year Global Country & Industry ETF Performance Dashboard

An interactive, daily-updating dashboard built with **Streamlit**, **Plotly**, **yfinance**, and **GitHub Actions**. This application tracks and visualizes calendar-year performance across **16 country stock market ETFs** and **16 U.S. sector & industry ETFs** spanning a 30-year timeframe (1996–2026).

---

## 🌟 Key Features

- **🌐 Country ETF Coverage**: Tracks 16 major developed and emerging market country ETFs:
  - **North America**: US (`SPY`), Canada (`EWC`), Mexico (`EWW`)
  - **Europe**: Germany (`EWG`), Switzerland (`EWL`), Sweden (`EWD`), United Kingdom (`EWU`), France (`EWQ`)
  - **Asia-Pacific**: Japan (`EWJ`), Australia (`EWA`), Singapore (`EWS`), China (`MCHI`), India (`INDA`), South Korea (`EWY`)
  - **Latin America**: Argentina (`ARGT`), Chile (`ECH`)
- **🏭 Sector & Industry ETF Coverage**: Includes 11 core GICS sectors plus specialized thematic & industry ETFs:
  - Core Sectors: `XLK` (Tech), `XLV` (Health Care), `XLY` (Discretionary), `XLP` (Staples), `XLE` (Energy), `XLF` (Financials), `XLI` (Industrials), `XLU` (Utilities), `XLB` (Materials), `XLRE` (Real Estate), `XLC` (Communications)
  - Specialized Industries: `SOXX` (Semiconductors), `ITA` (US Aerospace & Defense), `XAR` (S&P Aerospace & Defense), `MADE` (Manufacturing & Industrials), `CARZ` (Global Auto)
- **🎛️ Dynamic Features & Tabs**:
  - **📅 Annual Bar Chart & KPIs**: Interactive KPI cards showing Top Performer, Worst Performer, Average Return, and Market Spread alongside color-coded bar charts.
  - **🔥 30-Year Heatmap Quilt**: Full 30-year performance matrix revealing decade-long market cycles and sector rotation.
  - **📈 Head-to-Head Comparison & Growth**: Compare 2–6 custom ETFs head-to-head with interactive Growth of $10,000 line charts.
  - **⚖️ Risk vs. Return Analysis**: Scatter plot comparing compound annual returns (CAGR) vs annualized volatility.
  - **📥 Data Export**: Download filtered data tables directly to CSV.
- **⚡ Incremental Daily Updates**: Background **GitHub Actions** cron job updates current-year YTD returns every night at midnight UTC.

---

## 📁 Repository Structure

```text
sector_country/
├── .github/
│   └── workflows/
│       └── daily_update.yml  # GitHub Actions automated daily refresh workflow
├── app.py                    # Streamlit web application & Plotly visualizations
├── fetch_data.py             # Incremental Python data engine
├── data.json                 # Historical JSON data store
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

---

## 🚀 Quickstart & Local Setup

### 1. Repository Setup
Navigate to your project repository directory.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Data Engine
Run `fetch_data.py` to populate or update `data.json`:
```bash
python fetch_data.py
```

### 4. Launch Streamlit Dashboard
```bash
streamlit run app.py
```

---

## ☁️ Deploying to Streamlit Cloud

1. Push your repository to **GitHub**.
2. Visit Streamlit Cloud (share.streamlit.io) and log in with your GitHub account.
3. Click **New app**, select your repository, and set the main file path to `app.py`.
4. Click **Deploy**.

---

## 🔄 How the Daily Automated Update Works

The included GitHub Action (`.github/workflows/daily_update.yml`) runs automatically every day at midnight (UTC):
1. Spins up an automated runner.
2. Executes `fetch_data.py` to incrementally update current-year YTD returns in `data.json`.
3. Commits the updated `data.json` back to your main branch.
4. **Streamlit Cloud** detects the repository update and automatically refreshes your live app.

---

## 📄 License
Distributed under the MIT License.
