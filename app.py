import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import json

st.set_page_config(
    page_title="Global Market & Sector Performance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data(ttl=3600)
def load_data():
    try:
        with open("data.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error("Data file `data.json` not found. Please run `fetch_data.py` first.")
        st.stop()

data = load_data()
st.title("📈 30-Year Country & Industry ETF Performance Dashboard")
st.caption(f"Data updated daily via GitHub Actions | Last Sync: {data.get('last_updated', 'N/A')}")

st.sidebar.header("⚙️ Dashboard Controls")
view_type = st.sidebar.radio("Select View Mode", ["Country ETFs", "Industry & Sector ETFs"])
years_available = sorted([int(y) for y in data["country_returns"].keys()])
selected_year = st.sidebar.slider("Select Year", min_value=min(years_available), max_value=max(years_available), value=max(years_available))
sort_option = st.sidebar.radio("Sort Bars By", ["Alphabetical (A–Z)", "Performance Rank (Best to Worst)"])

if view_type == "Country ETFs":
    st.subheader(f"🌐 Country ETF Performance in {selected_year}")
    year_data = data["country_returns"].get(str(selected_year), {})
    records = []
    for symbol, ret in year_data.items():
        meta = data["country_meta"].get(symbol, {})
        records.append({"Ticker": symbol, "Name": meta.get("name", symbol), "Region": meta.get("region", "Other"), "Market Type": meta.get("type", "Other"), "Return (%)": ret})
    df_year = pd.DataFrame(records)
    if not df_year.empty:
        if sort_option == "Alphabetical (A–Z)":
            df_year = df_year.sort_values(by="Name", ascending=True)
        else:
            df_year = df_year.sort_values(by="Return (%)", ascending=False)
        df_year["Color"] = df_year["Return (%)"].apply(lambda x: "#10B981" if x >= 0 else "#EF4444")
        fig = px.bar(df_year, x="Name", y="Return (%)", color="Color", color_discrete_map="identity", hover_data=["Ticker", "Region", "Market Type"], text="Return (%)")
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(xaxis_title="Country", yaxis_title="Annual Return (%)", height=500, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### 📊 30-Year Historical Summary Statistics")
        hist_records = []
        for symbol, meta in data["country_meta"].items():
            returns = [y_data[symbol] for y_data in data["country_returns"].values() if symbol in y_data]
            if returns:
                cagr = (np.prod([(1 + r/100) for r in returns])) ** (1 / len(returns)) - 1
                vol = np.std(returns)
                hist_records.append({"Ticker": symbol, "Country": meta["name"], "Region": meta["region"], "Annualized Return (CAGR)": f"{cagr*100:.2f}%", "Volatility (Std Dev)": f"{vol:.2f}%", "Best Year": f"{max(returns):.1f}%", "Worst Year": f"{min(returns):.1f}%"})
        st.dataframe(pd.DataFrame(hist_records), use_container_width=True)
else:
    st.subheader(f"🏭 Industry & Sector ETF Performance in {selected_year}")
    year_data = data["industry_returns"].get(str(selected_year), {})
    records = []
    for symbol, ret in year_data.items():
        name = data["industry_meta"].get(symbol, symbol)
        records.append({"Ticker": symbol, "Industry": name, "Return (%)": ret})
    df_year = pd.DataFrame(records)
    if not df_year.empty:
        if sort_option == "Alphabetical (A–Z)":
            df_year = df_year.sort_values(by="Industry", ascending=True)
        else:
            df_year = df_year.sort_values(by="Return (%)", ascending=False)
        df_year["Color"] = df_year["Return (%)"].apply(lambda x: "#3B82F6" if x >= 0 else "#F59E0B")
        fig = px.bar(df_year, x="Industry", y="Return (%)", color="Color", color_discrete_map="identity", hover_data=["Ticker"], text="Return (%)")
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(xaxis_title="Industry / Sector ETF", yaxis_title="Annual Return (%)", height=500, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### 📊 30-Year Historical Summary Statistics")
        hist_records = []
        for symbol, name in data["industry_meta"].items():
            returns = [y_data[symbol] for y_data in data["industry_returns"].values() if symbol in y_data]
            if returns:
                cagr = (np.prod([(1 + r/100) for r in returns])) ** (1 / len(returns)) - 1
                vol = np.std(returns)
                hist_records.append({"Ticker": symbol, "Industry / Sector": name, "Annualized Return (CAGR)": f"{cagr*100:.2f}%", "Volatility (Std Dev)": f"{vol:.2f}%", "Best Year": f"{max(returns):.1f}%", "Worst Year": f"{min(returns):.1f}%"})
        st.dataframe(pd.DataFrame(hist_records), use_container_width=True)
