"""
📦 PART 6: Streamlit Dashboard
================================
Interactive business analytics dashboard for
Pharmaceutical Sales & Demand Analysis System
(Lupin Limited — Simulated)

Sections:
  🏠 Overview       — KPI cards, summary metrics
  📊 Sales Analytics — Top medicines, region, category, trends
  📦 Inventory      — Stock levels, alerts, reorder status
  🤖 Forecasting    — ML predictions, model metrics
  🗄️  SQL Queries   — Live SQL query explorer

Run:  streamlit run dashboard/app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import mysql.connector
from mysql.connector import Error
import json, os, sys, joblib

# ─────────────────────────────────────────────
# Page Config — must be FIRST streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="PharmaAnalytics | Lupin Limited",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Custom CSS — Dark Premium Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif !important; }

.main { background-color: #0d1117; }
.block-container { padding: 1.5rem 2rem 2rem; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
    border-right: 1px solid #30363d;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label { color: #8b949e !important; }

/* KPI Cards */
.kpi-card {
    background: linear-gradient(135deg, #161b22 0%, #1c2128 100%);
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
    transition: transform 0.2s, border-color 0.2s;
    position: relative;
    overflow: hidden;
}
.kpi-card:hover { transform: translateY(-3px); border-color: #58a6ff; }
.kpi-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, #58a6ff, #bc8cff);
}
.kpi-title { color: #8b949e; font-size: 0.78rem; font-weight: 600;
             text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.4rem; }
.kpi-value { color: #e6edf3; font-size: 1.9rem; font-weight: 700; line-height: 1; }
.kpi-sub   { color: #58a6ff; font-size: 0.78rem; margin-top: 0.3rem; }

/* Section Headers */
.section-header {
    display: flex; align-items: center; gap: 0.6rem;
    font-size: 1.2rem; font-weight: 700; color: #e6edf3;
    padding: 0.8rem 0; margin-bottom: 1rem;
    border-bottom: 1px solid #30363d;
}

/* Alert Badges */
.badge-red   { background:#3d1a1a; color:#f85149; border:1px solid #f85149;
               border-radius:6px; padding:2px 8px; font-size:0.75rem; font-weight:600; }
.badge-green { background:#1a3d22; color:#3fb950; border:1px solid #3fb950;
               border-radius:6px; padding:2px 8px; font-size:0.75rem; font-weight:600; }
.badge-yellow{ background:#3d2f0a; color:#d29922; border:1px solid #d29922;
               border-radius:6px; padding:2px 8px; font-size:0.75rem; font-weight:600; }

/* Metric delta */
[data-testid="metric-container"] { background:#161b22; border:1px solid #30363d;
    border-radius:10px; padding:0.8rem 1rem; }
[data-testid="metric-container"] label { color: #8b949e !important; }

/* Tables */
.dataframe { background: #161b22 !important; }

/* Divider */
hr { border-color: #30363d; }

/* Logo banner */
.logo-banner {
    background: linear-gradient(135deg, #0d1117 0%, #1c2128 50%, #0d1117 100%);
    border: 1px solid #30363d; border-radius: 16px;
    padding: 1.5rem 2rem; margin-bottom: 1.5rem;
    display: flex; align-items: center; justify-content: space-between;
}
.logo-title { font-size: 1.8rem; font-weight: 800; color: #e6edf3; }
.logo-sub   { color: #8b949e; font-size: 0.9rem; margin-top: 0.3rem; }
.status-dot { width:10px; height:10px; background:#3fb950; border-radius:50%;
              display:inline-block; margin-right:6px; animation: pulse 2s infinite; }
@keyframes pulse {
    0%,100% { box-shadow: 0 0 0 0 rgba(63,185,80,0.4); }
    50%      { box-shadow: 0 0 0 6px rgba(63,185,80,0); }
}
</style>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─────────────────────────────────────────────
# DB Config
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host": "localhost", "port": 3306,
    "user": "root",      "password": "",
    "database": "pharma_analytics", "charset": "utf8mb4",
}

@st.cache_resource
def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

@st.cache_data(ttl=300)
def sql(query, params=None):
    conn = mysql.connector.connect(**DB_CONFIG)
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

# Plotly dark template
DARK_TEMPLATE = dict(
    layout=go.Layout(
        paper_bgcolor="#0d1117", plot_bgcolor="#161b22",
        font=dict(color="#c9d1d9", family="Inter"),
        xaxis=dict(gridcolor="#21262d", linecolor="#30363d"),
        yaxis=dict(gridcolor="#21262d", linecolor="#30363d"),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#30363d"),
    )
)
COLORS = ["#58a6ff","#3fb950","#d29922","#f85149","#bc8cff","#ff7b72","#ffa657","#79c0ff"]

def apply_dark(fig):
    fig.update_layout(
        paper_bgcolor="#0d1117", plot_bgcolor="#161b22",
        font=dict(color="#c9d1d9", family="Inter"),
    )
    fig.update_xaxes(gridcolor="#21262d", linecolor="#30363d")
    fig.update_yaxes(gridcolor="#21262d", linecolor="#30363d")
    return fig

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:1rem 0;'>
        <div style='font-size:2.5rem;'>💊</div>
        <div style='font-weight:700; color:#e6edf3; font-size:1.1rem;'>PharmaAnalytics</div>
        <div style='color:#8b949e; font-size:0.8rem;'>Lupin Limited — Analytics Suite</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    page = st.selectbox("📂 Navigate to", [
        "🏠 Overview",
        "📊 Sales Analytics",
        "📦 Inventory Management",
        "🤖 Demand Forecasting",
        "🗄️ SQL Query Explorer",
    ])

    st.divider()
    st.markdown("**🔍 Global Filters**")

    try:
        years_df  = sql("SELECT DISTINCT year  FROM sales ORDER BY year")
        regions_df = sql("SELECT region_name FROM regions ORDER BY region_name")
        cats_df   = sql("SELECT DISTINCT category FROM medicines ORDER BY category")

        sel_years   = st.multiselect("📅 Year", years_df["year"].tolist(),
                                     default=years_df["year"].tolist())
        sel_regions = st.multiselect("🗺️ Region", regions_df["region_name"].tolist(),
                                     default=regions_df["region_name"].tolist())
        sel_cats    = st.multiselect("🏷️ Category", cats_df["category"].tolist(),
                                     default=cats_df["category"].tolist())
        filters_ok = True
    except Exception as e:
        st.error(f"⚠️ DB Error: {e}")
        filters_ok = False
        sel_years = []; sel_regions = []; sel_cats = []

    st.divider()
    st.markdown("""
    <div style='color:#8b949e; font-size:0.75rem; text-align:center;'>
        <span class='status-dot'></span>System Online<br>
        MySQL · Python · Streamlit<br>
        v1.0 — 2024
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Filter helper
# ─────────────────────────────────────────────
def build_filter_clause():
    clauses, params = [], []
    if sel_years:
        placeholders = ",".join(["%s"]*len(sel_years))
        clauses.append(f"s.year IN ({placeholders})")
        params.extend(sel_years)
    if sel_regions:
        placeholders = ",".join(["%s"]*len(sel_regions))
        clauses.append(f"r.region_name IN ({placeholders})")
        params.extend(sel_regions)
    if sel_cats:
        placeholders = ",".join(["%s"]*len(sel_cats))
        clauses.append(f"m.category IN ({placeholders})")
        params.extend(sel_cats)
    where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    return where, params

# ═══════════════════════════════════════════════════════
# PAGE: OVERVIEW
# ═══════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.markdown("""
    <div class='logo-banner'>
        <div>
            <div class='logo-title'>💊 PharmaAnalytics Dashboard</div>
            <div class='logo-sub'>Pharmaceutical Sales & Demand Analysis System — Lupin Limited</div>
        </div>
        <div style='text-align:right; color:#8b949e; font-size:0.85rem;'>
            <span class='status-dot'></span>Live Data<br>
            MySQL Connected<br>
            FY 2020–2024
        </div>
    </div>
    """, unsafe_allow_html=True)

    where, params = build_filter_clause()

    kpi_sql = f"""
        SELECT
            COUNT(DISTINCT s.sale_id)     AS total_sales,
            COUNT(DISTINCT s.medicine_id) AS total_medicines,
            SUM(s.revenue)                AS total_revenue,
            SUM(s.quantity_sold)          AS total_qty,
            COUNT(DISTINCT r.region_id)   AS active_regions
        FROM sales s
        JOIN medicines m USING(medicine_id)
        JOIN regions   r USING(region_id)
        {where}
    """
    kpi = sql(kpi_sql, params).iloc[0]

    low_stock = sql("""
        SELECT COUNT(*) AS cnt FROM inventory WHERE stock_status = 'Low Stock'
    """).iloc[0]["cnt"]

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    cards = [
        (c1, "💰 Total Revenue",     f"₹{kpi['total_revenue']/1e6:.2f}M", "Across all regions"),
        (c2, "📋 Total Sales",        f"{kpi['total_sales']:,}",            "Transaction records"),
        (c3, "💊 Medicines",          f"{kpi['total_medicines']:,}",         "Active products"),
        (c4, "📦 Units Sold",         f"{kpi['total_qty']/1e3:.1f}K",        "Total quantity"),
        (c5, "🗺️ Regions",           f"{kpi['active_regions']}",            "Geographic zones"),
        (c6, "⚠️ Low Stock",          f"{int(low_stock)}",                   "Need reorder"),
    ]
    for col, title, val, sub in cards:
        with col:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-title'>{title}</div>
                <div class='kpi-value'>{val}</div>
                <div class='kpi-sub'>{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Revenue Trend + Category Pie
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("<div class='section-header'>📈 Revenue Trend</div>", unsafe_allow_html=True)
        trend = sql(f"""
            SELECT s.year, s.month, SUM(s.revenue) AS revenue
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY s.year, s.month ORDER BY s.year, s.month
        """, params)
        trend["period"] = pd.to_datetime(
            trend["year"].astype(str)+"-"+trend["month"].astype(str).str.zfill(2))
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=trend["period"], y=trend["revenue"], mode="lines+markers",
            line=dict(color="#58a6ff", width=2.5),
            fill="tozeroy", fillcolor="rgba(88,166,255,0.1)",
            name="Revenue"
        ))
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=10,b=10),
                          yaxis_tickprefix="₹", yaxis_tickformat=".2s")
        apply_dark(fig)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("<div class='section-header'>🏷️ By Category</div>", unsafe_allow_html=True)
        cat_data = sql(f"""
            SELECT m.category, SUM(s.revenue) AS revenue
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY m.category ORDER BY revenue DESC
        """, params)
        fig2 = go.Figure(go.Pie(
            labels=cat_data["category"], values=cat_data["revenue"],
            hole=0.5, marker_colors=COLORS,
            textinfo="label+percent", textfont_size=11
        ))
        fig2.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0),
                           showlegend=False)
        apply_dark(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Region Comparison + Top 5 Medicines
    col3, col4 = st.columns(2)
    with col3:
        st.markdown("<div class='section-header'>🗺️ Region Performance</div>", unsafe_allow_html=True)
        reg_data = sql(f"""
            SELECT r.region_name, SUM(s.revenue) AS revenue
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY r.region_name ORDER BY revenue DESC
        """, params)
        fig3 = px.bar(reg_data, x="region_name", y="revenue",
                      color="region_name", color_discrete_sequence=COLORS,
                      labels={"region_name":"Region","revenue":"Revenue (₹)"})
        fig3.update_layout(height=280, showlegend=False, margin=dict(l=10,r=10,t=10,b=10),
                           yaxis_tickprefix="₹", yaxis_tickformat=".2s")
        apply_dark(fig3)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown("<div class='section-header'>💊 Top 5 Medicines</div>", unsafe_allow_html=True)
        top5 = sql(f"""
            SELECT m.medicine_name, SUM(s.revenue) AS revenue
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY m.medicine_name ORDER BY revenue DESC LIMIT 5
        """, params)
        fig4 = px.bar(top5, x="revenue", y="medicine_name", orientation="h",
                      color="revenue", color_continuous_scale=["#1c2128","#58a6ff"],
                      labels={"medicine_name":"","revenue":"Revenue (₹)"})
        fig4.update_layout(height=280, showlegend=False, margin=dict(l=10,r=10,t=10,b=10),
                           yaxis=dict(autorange="reversed"),
                           xaxis_tickprefix="₹", xaxis_tickformat=".2s",
                           coloraxis_showscale=False)
        apply_dark(fig4)
        st.plotly_chart(fig4, use_container_width=True)


# ═══════════════════════════════════════════════════════
# PAGE: SALES ANALYTICS
# ═══════════════════════════════════════════════════════
elif page == "📊 Sales Analytics":
    st.markdown("## 📊 Sales Analytics")
    where, params = build_filter_clause()

    tab1, tab2, tab3, tab4 = st.tabs(
        ["🏆 Top Medicines", "📅 Monthly Trends", "🗺️ Region Analysis", "🏷️ Category Deep Dive"]
    )

    with tab1:
        n = st.slider("Show Top N Medicines", 5, 20, 10)
        top_med = sql(f"""
            SELECT m.medicine_name, m.category,
                   SUM(s.quantity_sold) AS total_qty,
                   SUM(s.revenue) AS total_revenue
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY m.medicine_name, m.category
            ORDER BY total_revenue DESC LIMIT {n}
        """, params)
        col1, col2 = st.columns(2)
        with col1:
            fig = px.bar(top_med, x="total_revenue", y="medicine_name", orientation="h",
                         color="category", color_discrete_sequence=COLORS,
                         title=f"Top {n} Medicines by Revenue",
                         labels={"medicine_name":"","total_revenue":"Revenue (₹)","category":"Category"})
            fig.update_layout(yaxis=dict(autorange="reversed"), xaxis_tickprefix="₹",
                              xaxis_tickformat=".2s", height=450)
            apply_dark(fig); st.plotly_chart(fig, use_container_width=True)
        with col2:
            fig2 = px.bar(top_med, x="total_qty", y="medicine_name", orientation="h",
                          color="category", color_discrete_sequence=COLORS,
                          title=f"Top {n} Medicines by Quantity",
                          labels={"medicine_name":"","total_qty":"Qty Sold","category":"Category"})
            fig2.update_layout(yaxis=dict(autorange="reversed"), height=450)
            apply_dark(fig2); st.plotly_chart(fig2, use_container_width=True)
        st.dataframe(top_med.style.background_gradient(subset=["total_revenue"],
                     cmap="Blues"), use_container_width=True)

    with tab2:
        monthly = sql(f"""
            SELECT s.year, s.month,
                   SUM(s.revenue) AS revenue,
                   SUM(s.quantity_sold) AS qty
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY s.year, s.month ORDER BY s.year, s.month
        """, params)
        monthly["period"] = pd.to_datetime(
            monthly["year"].astype(str)+"-"+monthly["month"].astype(str).str.zfill(2))

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            subplot_titles=("Monthly Revenue (₹)","Monthly Units Sold"))
        fig.add_trace(go.Scatter(x=monthly["period"], y=monthly["revenue"],
                                 mode="lines+markers", name="Revenue",
                                 line=dict(color="#58a6ff",width=2.5),
                                 fill="tozeroy", fillcolor="rgba(88,166,255,0.1)"), row=1, col=1)
        fig.add_trace(go.Bar(x=monthly["period"], y=monthly["qty"],
                             name="Units Sold", marker_color="#3fb950", opacity=0.8), row=2, col=1)
        fig.update_layout(height=500, paper_bgcolor="#0d1117", plot_bgcolor="#161b22",
                          font_color="#c9d1d9", showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

        # YoY comparison
        yoy = monthly.groupby("year")["revenue"].sum().reset_index()
        fig2 = px.bar(yoy, x="year", y="revenue", color="year",
                      color_discrete_sequence=COLORS,
                      title="Year-over-Year Revenue",
                      labels={"year":"Year","revenue":"Total Revenue (₹)"})
        fig2.update_layout(yaxis_tickprefix="₹", yaxis_tickformat=".2s",
                           showlegend=False, height=300)
        apply_dark(fig2); st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        reg = sql(f"""
            SELECT r.region_name, m.category,
                   SUM(s.revenue) AS revenue,
                   SUM(s.quantity_sold) AS qty,
                   COUNT(s.sale_id) AS transactions
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY r.region_name, m.category
        """, params)
        reg_total = reg.groupby("region_name")[["revenue","qty"]].sum().reset_index()

        col1, col2 = st.columns(2)
        with col1:
            fig = px.pie(reg_total, names="region_name", values="revenue",
                         hole=0.4, color_discrete_sequence=COLORS,
                         title="Revenue Share by Region")
            apply_dark(fig); st.plotly_chart(fig, use_container_width=True)
        with col2:
            pivot = reg.pivot_table(index="region_name", columns="category",
                                    values="revenue", aggfunc="sum", fill_value=0)
            fig2 = px.imshow(pivot, color_continuous_scale="Blues",
                             title="Region × Category Revenue Heatmap",
                             labels=dict(color="Revenue (₹)"))
            apply_dark(fig2); st.plotly_chart(fig2, use_container_width=True)

        fig3 = px.bar(reg, x="region_name", y="revenue", color="category",
                      color_discrete_sequence=COLORS, barmode="stack",
                      title="Stacked Revenue by Region & Category",
                      labels={"region_name":"Region","revenue":"Revenue (₹)","category":"Category"})
        fig3.update_layout(yaxis_tickprefix="₹", yaxis_tickformat=".2s", height=350)
        apply_dark(fig3); st.plotly_chart(fig3, use_container_width=True)

    with tab4:
        cat = sql(f"""
            SELECT m.category,
                   COUNT(DISTINCT m.medicine_id) AS num_products,
                   SUM(s.revenue) AS revenue,
                   SUM(s.quantity_sold) AS qty,
                   AVG(s.unit_price) AS avg_price
            FROM sales s JOIN medicines m USING(medicine_id) JOIN regions r USING(region_id)
            {where} GROUP BY m.category ORDER BY revenue DESC
        """, params)

        c1,c2,c3 = st.columns(3)
        with c1:
            fig = px.bar(cat, x="category", y="revenue", color="category",
                         color_discrete_sequence=COLORS, title="Revenue by Category")
            fig.update_layout(showlegend=False, yaxis_tickprefix="₹", yaxis_tickformat=".2s")
            apply_dark(fig); st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig2 = px.bar(cat, x="category", y="qty", color="category",
                          color_discrete_sequence=COLORS, title="Quantity by Category")
            fig2.update_layout(showlegend=False)
            apply_dark(fig2); st.plotly_chart(fig2, use_container_width=True)
        with c3:
            fig3 = px.scatter(cat, x="avg_price", y="revenue", size="qty",
                              color="category", color_discrete_sequence=COLORS,
                              text="category", title="Price vs Revenue",
                              labels={"avg_price":"Avg Unit Price","revenue":"Revenue"})
            apply_dark(fig3); st.plotly_chart(fig3, use_container_width=True)

        st.dataframe(cat.style.background_gradient(subset=["revenue"], cmap="Blues"),
                     use_container_width=True)


# ═══════════════════════════════════════════════════════
# PAGE: INVENTORY MANAGEMENT
# ═══════════════════════════════════════════════════════
elif page == "📦 Inventory Management":
    st.markdown("## 📦 Inventory Management")

    inv = sql("""
        SELECT m.medicine_name, m.category,
               i.stock_available, i.reorder_level,
               i.stock_status, i.expiry_date,
               (i.stock_available - i.reorder_level) AS buffer_qty,
               i.sale_id
        FROM inventory i JOIN medicines m USING(medicine_id)
        ORDER BY i.stock_status DESC, i.stock_available ASC
    """)

    # KPIs
    total_inv  = inv["stock_available"].sum()
    low_count  = (inv["stock_status"] == "Low Stock").sum()
    ok_count   = (inv["stock_status"] == "Adequate").sum()
    avg_stock  = inv["stock_available"].mean()

    c1,c2,c3,c4 = st.columns(4)
    for col, title, val, sub in [
        (c1,"📦 Total Stock",    f"{total_inv:,}","Units available"),
        (c2,"✅ Adequate",       f"{ok_count}",  "Well-stocked medicines"),
        (c3,"⚠️ Low Stock",      f"{low_count}",  "Need reorder"),
        (c4,"📊 Avg Stock",      f"{avg_stock:.0f}","Per record"),
    ]:
        with col:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-title'>{title}</div>
                <div class='kpi-value'>{val}</div>
                <div class='kpi-sub'>{sub}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Stock Status Gauge Chart
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 🟡 Stock Distribution")
        stock_by_cat = inv.groupby("category")["stock_available"].sum().reset_index()
        fig = px.bar(stock_by_cat, x="category", y="stock_available",
                     color="category", color_discrete_sequence=COLORS,
                     title="Stock Available by Category",
                     labels={"stock_available":"Units","category":"Category"})
        fig.update_layout(showlegend=False, height=300)
        apply_dark(fig); st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### ⚠️ Low vs Adequate Stock")
        status_counts = inv["stock_status"].value_counts().reset_index()
        status_counts.columns = ["status","count"]
        color_map = {"Low Stock":"#f85149","Adequate":"#3fb950"}
        fig2 = px.pie(status_counts, names="status", values="count", hole=0.55,
                      color="status", color_discrete_map=color_map)
        center_text = f"<b>{len(inv)}</b><br>Records"
        fig2.update_layout(height=300,
            annotations=[dict(text=center_text, x=0.5, y=0.5,
                              font_size=14, showarrow=False, font_color="#e6edf3")])
        apply_dark(fig2); st.plotly_chart(fig2, use_container_width=True)

    # Stock vs Reorder Level
    st.markdown("#### 📉 Stock vs Reorder Level — Medicine View")
    med_inv = inv.groupby("medicine_name").agg(
        stock=("stock_available","mean"),
        reorder=("reorder_level","mean"),
        status=("stock_status", lambda x: "Low Stock" if (x=="Low Stock").any() else "Adequate")
    ).reset_index()
    med_inv = med_inv.sort_values("stock")

    fig3 = go.Figure()
    colors_bar = ["#f85149" if s=="Low Stock" else "#3fb950" for s in med_inv["status"]]
    fig3.add_trace(go.Bar(x=med_inv["medicine_name"], y=med_inv["stock"],
                          name="Stock Available", marker_color=colors_bar))
    fig3.add_trace(go.Scatter(x=med_inv["medicine_name"], y=med_inv["reorder"],
                              mode="lines+markers", name="Reorder Level",
                              line=dict(color="#d29922", width=2, dash="dash")))
    fig3.update_layout(height=400, paper_bgcolor="#0d1117", plot_bgcolor="#161b22",
                       font_color="#c9d1d9", barmode="group")
    st.plotly_chart(fig3, use_container_width=True)

    # Low Stock Alerts Table
    st.markdown("#### 🚨 Low Stock Alerts")
    low_df = inv[inv["stock_status"] == "Low Stock"][
        ["medicine_name","category","stock_available","reorder_level","buffer_qty","expiry_date"]
    ].drop_duplicates("medicine_name").sort_values("buffer_qty")

    if len(low_df) > 0:
        st.warning(f"⚠️ {len(low_df)} medicines are below reorder level!")
        st.dataframe(low_df.style.applymap(
            lambda v: "background-color:#3d1a1a; color:#f85149;" if isinstance(v,str) and v=="Low Stock" else "",
        ), use_container_width=True)
    else:
        st.success("✅ All medicines are well-stocked!")

    with st.expander("📋 Full Inventory Table"):
        st.dataframe(inv[["medicine_name","category","stock_available",
                           "reorder_level","stock_status","expiry_date"]
                    ].drop_duplicates("medicine_name"),
                     use_container_width=True)


# ═══════════════════════════════════════════════════════
# PAGE: DEMAND FORECASTING
# ═══════════════════════════════════════════════════════
elif page == "🤖 Demand Forecasting":
    st.markdown("## 🤖 Demand Forecasting — Linear Regression")

    ML_DIR = os.path.join(BASE_DIR, "..", "ml")
    metrics_path  = os.path.join(ML_DIR, "model_metrics.json")
    forecast_path = os.path.join(ML_DIR, "forecast_results.csv")

    if not os.path.exists(metrics_path):
        st.warning("⚠️ Model not trained yet. Run `python ml/demand_forecast.py` first.")
        st.code("cd pharma_analytics\npython ml/demand_forecast.py", language="bash")
        st.stop()

    with open(metrics_path) as f:
        metrics = json.load(f)

    df_forecast = pd.read_csv(forecast_path)

    # Model Metrics
    st.markdown("### 📊 Model Performance Metrics")
    m1,m2,m3,m4 = st.columns(4)
    metric_data = [
        (m1,"MAE",  f"{metrics['MAE']:,.2f}",  "Mean Absolute Error"),
        (m2,"MSE",  f"{metrics['MSE']:,.2f}",  "Mean Squared Error"),
        (m3,"RMSE", f"{metrics['RMSE']:,.2f}", "Root Mean Square Error"),
        (m4,"R² Score", f"{metrics['R2']:.4f}","Model Fit Quality"),
    ]
    for col, label, val, desc in metric_data:
        with col:
            color = "#3fb950" if label == "R² Score" and metrics["R2"] > 0.7 else "#58a6ff"
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-title'>{label}</div>
                <div class='kpi-value' style='color:{color};font-size:1.6rem;'>{val}</div>
                <div class='kpi-sub'>{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Forecast Chart
    st.markdown("### 📅 6-Month Demand Forecast")
    hist = sql("""
        SELECT year, month, SUM(quantity_sold) AS qty
        FROM sales GROUP BY year, month ORDER BY year, month
    """)
    hist["period"] = pd.to_datetime(
        hist["year"].astype(str)+"-"+hist["month"].astype(str).str.zfill(2))

    df_forecast["period"] = pd.to_datetime(
        df_forecast["year"].astype(str)+"-"+df_forecast["month"].astype(str).str.zfill(2))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hist["period"], y=hist["qty"], name="Historical Sales",
        mode="lines+markers", line=dict(color="#58a6ff", width=2.5),
        fill="tozeroy", fillcolor="rgba(88,166,255,0.08)"
    ))
    fig.add_trace(go.Scatter(
        x=df_forecast["period"], y=df_forecast["predicted_qty"],
        name="Forecasted Demand", mode="lines+markers+text",
        line=dict(color="#3fb950", width=2.5, dash="dash"),
        marker=dict(size=8, symbol="diamond"),
        text=df_forecast["predicted_qty"].astype(int).astype(str),
        textposition="top center",
        fill="tozeroy", fillcolor="rgba(63,185,80,0.06)"
    ))
    fig.add_vline(x=str(hist["period"].max()), line_dash="dot",
                  line_color="#d29922", annotation_text="Forecast →",
                  annotation_font_color="#d29922")
    fig.update_layout(
        height=420, paper_bgcolor="#0d1117", plot_bgcolor="#161b22",
        font_color="#c9d1d9",
        xaxis_title="Month", yaxis_title="Quantity Sold",
        legend=dict(bgcolor="rgba(0,0,0,0)")
    )
    st.plotly_chart(fig, use_container_width=True)

    # Forecast Table
    st.markdown("### 📋 Forecast Details")
    display_fc = df_forecast[["year","month","predicted_qty","predicted_revenue"]].copy()
    display_fc["predicted_revenue"] = display_fc["predicted_revenue"].apply(lambda x: f"₹{x:,.2f}")
    display_fc.columns = ["Year","Month","Predicted Units","Predicted Revenue"]
    st.dataframe(display_fc, use_container_width=True)

    st.info("""
    💡 **Model Details:**
    - **Algorithm**: Linear Regression (scikit-learn)
    - **Features**: Month period, Sine/Cosine seasonality encoding, Year normalization
    - **Training**: 80% historical data | **Testing**: 20% holdout
    - **Seasonality**: Winter months (Nov–Jan) show higher demand
    """)

    # Forecast chart image if available
    viz_chart = os.path.join(BASE_DIR, "..", "visualizations", "09_demand_forecast.png")
    if os.path.exists(viz_chart):
        with st.expander("🖼️ View Matplotlib Forecast Chart"):
            st.image(viz_chart, use_container_width=True)


# ═══════════════════════════════════════════════════════
# PAGE: SQL QUERY EXPLORER
# ═══════════════════════════════════════════════════════
elif page == "🗄️ SQL Query Explorer":
    st.markdown("## 🗄️ SQL Query Explorer")
    st.markdown("Run live SQL queries against the MySQL database and view results instantly.")

    preset_queries = {
        "🏆 Top 10 Medicines by Revenue": """
SELECT m.medicine_name, m.category,
       SUM(s.quantity_sold) AS total_qty,
       SUM(s.revenue) AS total_revenue
FROM sales s JOIN medicines m USING(medicine_id)
GROUP BY m.medicine_id, m.medicine_name, m.category
ORDER BY total_revenue DESC LIMIT 10""",

        "🗺️ Region-wise Sales Summary": """
SELECT r.region_name,
       SUM(s.quantity_sold) AS total_qty,
       SUM(s.revenue) AS total_revenue,
       COUNT(s.sale_id) AS total_transactions
FROM sales s JOIN regions r USING(region_id)
GROUP BY r.region_name ORDER BY total_revenue DESC""",

        "📅 Monthly Revenue Trend": """
SELECT year, month,
       SUM(revenue) AS monthly_revenue,
       SUM(quantity_sold) AS monthly_qty
FROM sales GROUP BY year, month ORDER BY year, month""",

        "⚠️ Low Stock Medicines": """
SELECT m.medicine_name, m.category,
       i.stock_available, i.reorder_level,
       (i.reorder_level - i.stock_available) AS shortage_qty
FROM inventory i JOIN medicines m USING(medicine_id)
WHERE i.stock_status = 'Low Stock'
ORDER BY shortage_qty DESC LIMIT 20""",

        "🚚 Top 10 Distributors": """
SELECT d.distributor_name, r.region_name,
       COUNT(s.sale_id) AS num_sales,
       SUM(s.revenue) AS total_revenue
FROM sales s
JOIN distributors d USING(distributor_id)
JOIN regions r ON d.region_id = r.region_id
GROUP BY d.distributor_name, r.region_name
ORDER BY total_revenue DESC LIMIT 10""",

        "📅 Quarterly Revenue": """
SELECT year, quarter,
       SUM(revenue) AS quarterly_revenue,
       SUM(quantity_sold) AS quarterly_qty
FROM sales GROUP BY year, quarter ORDER BY year, quarter""",
    }

    selected_preset = st.selectbox("📂 Quick Queries", ["Custom..."] + list(preset_queries.keys()))
    default_q = preset_queries.get(selected_preset, "SELECT * FROM sales LIMIT 10")

    query = st.text_area("✏️ SQL Query", value=default_q, height=130)

    col1, col2 = st.columns([1, 4])
    with col1:
        run = st.button("▶️ Run Query", type="primary", use_container_width=True)

    if run and query.strip():
        try:
            with st.spinner("Executing query..."):
                result = sql(query)
            st.success(f"✅ Query returned {len(result):,} rows")
            st.dataframe(result, use_container_width=True)

            # Quick chart if numeric columns exist
            num_cols = result.select_dtypes(include="number").columns.tolist()
            str_cols = result.select_dtypes(include="object").columns.tolist()
            if num_cols and str_cols:
                with st.expander("📊 Auto-Visualization"):
                    x_col = st.selectbox("X axis", str_cols)
                    y_col = st.selectbox("Y axis", num_cols)
                    fig = px.bar(result, x=x_col, y=y_col,
                                 color_discrete_sequence=COLORS)
                    apply_dark(fig)
                    st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"❌ Query Error: {e}")
