import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json

st.set_page_config(
    page_title="Global Market & Sector Performance Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished cards and UI elements
st.markdown("""
<style>
    .metric-card {
        background-color: #1E293B;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #334155;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .metric-value-pos { font-size: 24px; font-weight: bold; color: #10B981; }
    .metric-value-neg { font-size: 24px; font-weight: bold; color: #EF4444; }
    .metric-value-neutral { font-size: 24px; font-weight: bold; color: #3B82F6; }
    .metric-label { font-size: 13px; color: #94A3B8; text-transform: uppercase; tracking: 1px; }
</style>
""", unsafe_allow_html=True)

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
st.caption(f"⚡ Live Data Sync via GitHub Actions | Last Sync: **{data.get('last_updated', 'N/A')}**")

st.sidebar.header("🎛️ Global Controls")
dataset_choice = st.sidebar.radio("Select View Mode", ["🌐 Country Stock Markets", "🏭 Industry & Sector ETFs"])

if dataset_choice == "🌐 Country Stock Markets":
    meta_dict = data["country_meta"]
    returns_dict = data["country_returns"]
    name_key = "name"
else:
    meta_dict = data["industry_meta"]
    returns_dict = data["industry_returns"]
    name_key = "name"

years_available = sorted([int(y) for y in returns_dict.keys()])

# Main Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📅 Annual Bar Chart & KPIs",
    "🔥 30-Year Heatmap Quilt",
    "📈 Head-to-Head Comparison & Growth",
    "⚖️ Risk vs. Return (Scatter Analysis)"
])

# ---------------------------------------------------------
# TAB 1: Annual Bar Chart & KPIs
# ---------------------------------------------------------
with tab1:
    col_ctrl1, col_ctrl2, col_ctrl3 = st.columns([2, 1, 1])
    with col_ctrl1:
        selected_year = st.slider("Select Calendar Year", min_value=min(years_available), max_value=max(years_available), value=max(years_available))
    with col_ctrl2:
        sort_by = st.selectbox("Sort Order", ["Performance Rank (Best to Worst)", "Alphabetical (A–Z)"])
    with col_ctrl3:
        if dataset_choice == "🌐 Country Stock Markets":
            region_filter = st.selectbox("Filter Region", ["All Regions", "North America", "Europe", "Asia-Pacific", "Latin America"])
        else:
            region_filter = "All Regions"

    year_data = returns_dict.get(str(selected_year), {})
    records = []
    for symbol, ret in year_data.items():
        meta = meta_dict.get(symbol, {})
        if isinstance(meta, dict):
            asset_name = meta.get("name", symbol)
            region = meta.get("region", "General")
            m_type = meta.get("type", "General")
        else:
            asset_name = meta
            region = "General"
            m_type = "General"
            
        if region_filter != "All Regions" and region != region_filter:
            continue
            
        records.append({
            "Ticker": symbol,
            "Name": asset_name,
            "Region": region,
            "Market Type": m_type,
            "Return (%)": ret
        })
        
    df_year = pd.DataFrame(records)
    
    if not df_year.empty:
        # Top KPI Cards
        best_row = df_year.loc[df_year["Return (%)"].idxmax()]
        worst_row = df_year.loc[df_year["Return (%)"].idxmin()]
        avg_ret = df_year["Return (%)"].mean()
        spread = best_row["Return (%)"] - worst_row["Return (%)"]
        
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.markdown(f'''<div class="metric-card"><div class="metric-label">🏆 Best Performer ({selected_year})</div>
            <div class="metric-value-pos">{best_row["Name"]} ({best_row["Ticker"]})</div>
            <div style="color:#10B981; font-weight:600;">+{best_row["Return (%)"]:.1f}%</div></div>''', unsafe_allow_html=True)
        with kpi2:
            st.markdown(f'''<div class="metric-card"><div class="metric-label">📉 Worst Performer ({selected_year})</div>
            <div class="metric-value-neg">{worst_row["Name"]} ({worst_row["Ticker"]})</div>
            <div style="color:#EF4444; font-weight:600;">{worst_row["Return (%)"]:.1f}%</div></div>''', unsafe_allow_html=True)
        with kpi3:
            st.markdown(f'''<div class="metric-card"><div class="metric-label">📊 Group Average</div>
            <div class="metric-value-neutral">{avg_ret:+.1f}%</div>
            <div style="color:#94A3B8; font-size:12px;">Across {len(df_year)} Assets</div></div>''', unsafe_allow_html=True)
        with kpi4:
            st.markdown(f'''<div class="metric-card"><div class="metric-label">↕️ Market Spread</div>
            <div class="metric-value-neutral">{spread:.1f}% pts</div>
            <div style="color:#94A3B8; font-size:12px;">Top minus Bottom</div></div>''', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        
        if sort_by == "Alphabetical (A–Z)":
            df_year = df_year.sort_values(by="Name", ascending=True)
        else:
            df_year = df_year.sort_values(by="Return (%)", ascending=False)
            
        df_year["Color"] = df_year["Return (%)"].apply(lambda x: "#10B981" if x >= 0 else "#EF4444")
        
        fig_bar = px.bar(
            df_year,
            x="Name",
            y="Return (%)",
            color="Color",
            color_discrete_map="identity",
            hover_data=["Ticker", "Region", "Market Type"],
            text="Return (%)",
            title=f"Annual Performance Comparison in {selected_year}"
        )
        fig_bar.update_traces(texttemplate='%{text:+.1f}%', textposition='outside', cliponaxis=False)
        fig_bar.update_layout(
            xaxis_title="Asset / Index",
            yaxis_title="Annual Return (%)",
            height=520,
            showlegend=False,
            margin=dict(t=50, b=80, l=40, r=40)
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        
        with st.expander("📋 View & Export Raw Data Table"):
            st.dataframe(df_year[["Ticker", "Name", "Region", "Market Type", "Return (%)"]], use_container_width=True)
            csv_data = df_year.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Filtered Data as CSV", data=csv_data, file_name=f"etf_returns_{selected_year}.csv", mime="text/csv")

# ---------------------------------------------------------
# TAB 2: 30-Year Heatmap Quilt
# ---------------------------------------------------------
with tab2:
    st.subheader("🔥 30-Year Historical Performance Heatmap Matrix (1996–2026)")
    st.caption("Identify market cycles, rotation, and decade-long leadership patterns across international markets and sectors.")
    
    heatmap_matrix = []
    asset_names = []
    symbols = list(meta_dict.keys())
    
    for sym in symbols:
        meta = meta_dict.get(sym, {})
        aname = meta.get("name", sym) if isinstance(meta, dict) else meta
        asset_names.append(f"{aname} ({sym})")
        
        row_returns = []
        for yr in years_available:
            ret = returns_dict.get(str(yr), {}).get(sym, np.nan)
            row_returns.append(ret)
        heatmap_matrix.append(row_returns)
        
    fig_heat = px.imshow(
        heatmap_matrix,
        x=[str(y) for y in years_available],
        y=asset_names,
        color_continuous_scale="RdYlGn",
        color_continuous_midpoint=0,
        labels=dict(x="Year", y="Asset", color="Return (%)"),
        aspect="auto"
    )
    fig_heat.update_layout(height=650, margin=dict(t=30, b=40, l=150, r=40))
    st.plotly_chart(fig_heat, use_container_width=True)

# ---------------------------------------------------------
# TAB 3: Head-to-Head Comparison & Growth of $10k
# ---------------------------------------------------------
with tab3:
    st.subheader("📈 Interactive Multi-Asset Growth & Cumulative Return Tracker")
    
    all_tickers = list(meta_dict.keys())
    default_tickers = all_tickers[:3]
    selected_tickers = st.multiselect("Select ETFs to Compare Head-to-Head", options=all_tickers, default=default_tickers)
    
    if selected_tickers:
        cumulative_data = []
        for yr in years_available:
            y_ret = returns_dict.get(str(yr), {})
            row = {"Year": yr}
            for sym in selected_tickers:
                row[sym] = y_ret.get(sym, 0.0)
            cumulative_data.append(row)
            
        df_cum = pd.DataFrame(cumulative_data)
        
        # Calculate Growth of $10,000
        growth_data = []
        current_values = {sym: 10000.0 for sym in selected_tickers}
        
        for idx, row in df_cum.iterrows():
            g_row = {"Year": row["Year"]}
            for sym in selected_tickers:
                ret = row[sym]
                current_values[sym] *= (1 + ret / 100.0)
                g_row[sym] = round(current_values[sym], 2)
            growth_data.append(g_row)
            
        df_growth = pd.DataFrame(growth_data)
        
        fig_line = go.Figure()
        for sym in selected_tickers:
            meta = meta_dict.get(sym, {})
            label = meta.get("name", sym) if isinstance(meta, dict) else meta
            fig_line.add_trace(go.Scatter(
                x=df_growth["Year"],
                y=df_growth[sym],
                mode="lines+markers",
                name=f"{label} ({sym})"
            ))
            
        fig_line.update_layout(
            title="Growth of $10,000 Initial Investment (1996–2026)",
            xaxis_title="Year",
            yaxis_title="Portfolio Value (USD)",
            height=500,
            hovermode="x unified"
        )
        st.plotly_chart(fig_line, use_container_width=True)
        
        # Summary Head-to-Head Comparison Table
        st.markdown("### 📊 Head-to-Head Performance Summary")
        h2h_records = []
        for sym in selected_tickers:
            meta = meta_dict.get(sym, {})
            aname = meta.get("name", sym) if isinstance(meta, dict) else meta
            rets = [returns_dict.get(str(y), {}).get(sym) for y in years_available if sym in returns_dict.get(str(y), {})]
            if rets:
                cagr = (np.prod([(1 + r/100) for r in rets])) ** (1 / len(rets)) - 1
                vol = np.std(rets)
                final_val = df_growth[sym].iloc[-1]
                h2h_records.append({
                    "Ticker": sym,
                    "Name": aname,
                    "Compound Return (CAGR)": f"{cagr*100:.2f}%",
                    "Volatility (Std Dev)": f"{vol:.2f}%",
                    "Final Value of $10k": f"${final_val:,.2f}",
                    "Best Single Year": f"{max(rets):+.1f}%",
                    "Worst Single Year": f"{min(rets):+.1f}%"
                })
        st.dataframe(pd.DataFrame(h2h_records), use_container_width=True)

# ---------------------------------------------------------
# TAB 4: Risk vs Return Scatter Plot
# ---------------------------------------------------------
with tab4:
    st.subheader("⚖️ Risk vs. Return Profile (30-Year Annualized CAGR vs. Volatility)")
    st.caption("Upper-left quadrant indicates superior risk-adjusted returns (higher annualized return with lower annual volatility).")
    
    scatter_records = []
    for sym, meta in meta_dict.items():
        aname = meta.get("name", sym) if isinstance(meta, dict) else meta
        region = meta.get("region", "General") if isinstance(meta, dict) else "General"
        m_type = meta.get("type", "General") if isinstance(meta, dict) else "General"
        
        rets = [returns_dict.get(str(y), {}).get(sym) for y in years_available if sym in returns_dict.get(str(y), {})]
        if rets and len(rets) > 5:
            cagr = ((np.prod([(1 + r/100) for r in rets])) ** (1 / len(rets)) - 1) * 100
            vol = np.std(rets)
            scatter_records.append({
                "Ticker": sym,
                "Name": aname,
                "Region": region,
                "Market Type": m_type,
                "CAGR (%)": round(cagr, 2),
                "Volatility (%)": round(vol, 2)
            })
            
    df_scatter = pd.DataFrame(scatter_records)
    
    if not df_scatter.empty:
        fig_scat = px.scatter(
            df_scatter,
            x="Volatility (%)",
            y="CAGR (%)",
            text="Ticker",
            color="Region" if dataset_choice == "🌐 Country Stock Markets" else "Market Type",
            size_max=15,
            hover_data=["Name", "CAGR (%)", "Volatility (%)"],
            title="30-Year Annualized Return vs Volatility"
        )
        fig_scat.update_traces(textposition='top center', marker=dict(size=12))
        fig_scat.update_layout(
            xaxis_title="Annualized Volatility (Std Dev %)",
            yaxis_title="Compound Annual Return (CAGR %)",
            height=550
        )
        st.plotly_chart(fig_scat, use_container_width=True)

st.markdown("---")
st.markdown("💡 *Built with Streamlit, Plotly, yfinance, and GitHub Actions.*")
