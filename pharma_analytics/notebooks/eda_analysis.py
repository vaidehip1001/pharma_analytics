"""
📦 PART 4: Exploratory Data Analysis & Visualizations
========================================================
Connects to MySQL, retrieves data, performs EDA,
and saves 8 professional charts to /visualizations/

Charts generated:
  1. Monthly Revenue Trend (Line)
  2. Top 10 Medicines by Revenue (Bar)
  3. Region-wise Sales Comparison (Bar)
  4. Category-wise Revenue (Pie)
  5. Stock Status Distribution (Donut)
  6. Quarterly Revenue by Year (Grouped Bar)
  7. Top Distributors by Revenue (Horizontal Bar)
  8. Heatmap: Medicine × Month Sales

Run AFTER db_connect.py
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")               # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.db_connect import query_to_df

# ─────────────────────────────────────────────
# Output directory
# ─────────────────────────────────────────────
VIZ_DIR = os.path.join(os.path.dirname(__file__), "..", "visualizations")
os.makedirs(VIZ_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# Global Style
# ─────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "#0d1117",
    "axes.facecolor":   "#161b22",
    "axes.edgecolor":   "#30363d",
    "axes.labelcolor":  "#c9d1d9",
    "xtick.color":      "#c9d1d9",
    "ytick.color":      "#c9d1d9",
    "text.color":       "#c9d1d9",
    "grid.color":       "#21262d",
    "font.family":      "DejaVu Sans",
    "font.size":        10,
})

ACCENT   = "#58a6ff"
GREEN    = "#3fb950"
ORANGE   = "#d29922"
RED      = "#f85149"
PURPLE   = "#bc8cff"
PALETTE  = [ACCENT, GREEN, ORANGE, RED, PURPLE, "#ff7b72", "#ffa657", "#79c0ff"]

def save(fig, name):
    path = os.path.join(VIZ_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✅ Saved: {name}")
    return path

print("=" * 55)
print("  EDA & VISUALIZATION PIPELINE")
print("=" * 55)

# ═══════════════════════════════════════════════════════
# CHART 1: Monthly Revenue Trend (Line Chart)
# ═══════════════════════════════════════════════════════
df_monthly = query_to_df("""
    SELECT year, month,
           SUM(revenue) AS monthly_revenue,
           SUM(quantity_sold) AS monthly_qty
    FROM sales
    GROUP BY year, month
    ORDER BY year, month
""")
df_monthly["period"] = pd.to_datetime(
    df_monthly["year"].astype(str) + "-" + df_monthly["month"].astype(str).str.zfill(2)
)

fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(df_monthly["period"], df_monthly["monthly_revenue"],
        color=ACCENT, linewidth=2.5, marker="o", markersize=4, label="Revenue (₹)")
ax.fill_between(df_monthly["period"], df_monthly["monthly_revenue"],
                alpha=0.15, color=ACCENT)
ax.set_title("📈 Monthly Revenue Trend (2020–2024)", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
ax.legend()
ax.grid(True, alpha=0.3)
fig.tight_layout()
save(fig, "01_monthly_revenue_trend.png")

# ═══════════════════════════════════════════════════════
# CHART 2: Top 10 Medicines by Revenue (Bar)
# ═══════════════════════════════════════════════════════
df_top_med = query_to_df("""
    SELECT m.medicine_name, m.category,
           SUM(s.revenue) AS total_revenue
    FROM sales s JOIN medicines m USING(medicine_id)
    GROUP BY m.medicine_id, m.medicine_name, m.category
    ORDER BY total_revenue DESC LIMIT 10
""")

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(df_top_med["medicine_name"][::-1],
               df_top_med["total_revenue"][::-1],
               color=PALETTE[:len(df_top_med)], height=0.6)
for bar, val in zip(bars, df_top_med["total_revenue"][::-1]):
    ax.text(bar.get_width() + 500, bar.get_y() + bar.get_height()/2,
            f"₹{val/1000:.1f}K", va="center", fontsize=9, color="#c9d1d9")
ax.set_title("💊 Top 10 Medicines by Revenue", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Total Revenue (₹)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
ax.grid(True, axis="x", alpha=0.3)
fig.tight_layout()
save(fig, "02_top_medicines_revenue.png")

# ═══════════════════════════════════════════════════════
# CHART 3: Region-wise Sales Comparison (Bar)
# ═══════════════════════════════════════════════════════
df_region = query_to_df("""
    SELECT r.region_name,
           SUM(s.revenue)       AS total_revenue,
           SUM(s.quantity_sold) AS total_qty
    FROM sales s JOIN regions r USING(region_id)
    GROUP BY r.region_name ORDER BY total_revenue DESC
""")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].bar(df_region["region_name"], df_region["total_revenue"],
            color=PALETTE[:len(df_region)], width=0.5)
axes[0].set_title("Region-wise Revenue", fontsize=12, fontweight="bold")
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
axes[0].set_ylabel("Revenue (₹)")
axes[0].grid(True, axis="y", alpha=0.3)

axes[1].bar(df_region["region_name"], df_region["total_qty"],
            color=PALETTE[:len(df_region)], width=0.5, alpha=0.85)
axes[1].set_title("Region-wise Quantity Sold", fontsize=12, fontweight="bold")
axes[1].set_ylabel("Quantity Sold")
axes[1].grid(True, axis="y", alpha=0.3)

fig.suptitle("🗺️ Region-wise Sales Comparison", fontsize=14, fontweight="bold", y=1.01)
fig.tight_layout()
save(fig, "03_region_sales_comparison.png")

# ═══════════════════════════════════════════════════════
# CHART 4: Category-wise Revenue (Pie)
# ═══════════════════════════════════════════════════════
df_cat = query_to_df("""
    SELECT m.category, SUM(s.revenue) AS total_revenue
    FROM sales s JOIN medicines m USING(medicine_id)
    GROUP BY m.category ORDER BY total_revenue DESC
""")

fig, ax = plt.subplots(figsize=(9, 7))
wedges, texts, autotexts = ax.pie(
    df_cat["total_revenue"], labels=df_cat["category"],
    autopct="%1.1f%%", colors=PALETTE[:len(df_cat)],
    startangle=140, pctdistance=0.82,
    wedgeprops={"edgecolor": "#0d1117", "linewidth": 2}
)
for t in autotexts:
    t.set_fontsize(9); t.set_color("white")
ax.set_title("🏷️ Category-wise Revenue Distribution", fontsize=14, fontweight="bold", pad=15)
fig.tight_layout()
save(fig, "04_category_revenue_pie.png")

# ═══════════════════════════════════════════════════════
# CHART 5: Stock Status Distribution (Donut)
# ═══════════════════════════════════════════════════════
df_stock = query_to_df("""
    SELECT stock_status, COUNT(*) AS count
    FROM inventory GROUP BY stock_status
""")

fig, ax = plt.subplots(figsize=(7, 7))
colors_stock = [GREEN if s == "Adequate" else RED for s in df_stock["stock_status"]]
wedges, texts, autotexts = ax.pie(
    df_stock["count"], labels=df_stock["stock_status"],
    autopct="%1.1f%%", colors=colors_stock,
    startangle=90, pctdistance=0.75,
    wedgeprops={"edgecolor": "#0d1117", "linewidth": 3, "width": 0.55}
)
for t in autotexts:
    t.set_fontsize(11); t.set_color("white")
ax.set_title("📦 Inventory Stock Status", fontsize=14, fontweight="bold", pad=15)
# Center text
total = df_stock["count"].sum()
ax.text(0, 0, f"Total\n{total:,}", ha="center", va="center",
        fontsize=13, fontweight="bold", color="#c9d1d9")
fig.tight_layout()
save(fig, "05_stock_status_donut.png")

# ═══════════════════════════════════════════════════════
# CHART 6: Quarterly Revenue by Year (Grouped Bar)
# ═══════════════════════════════════════════════════════
df_qtr = query_to_df("""
    SELECT year, quarter, SUM(revenue) AS quarterly_revenue
    FROM sales GROUP BY year, quarter ORDER BY year, quarter
""")
pivot_qtr = df_qtr.pivot(index="quarter", columns="year", values="quarterly_revenue").fillna(0)

fig, ax = plt.subplots(figsize=(12, 5))
x = np.arange(len(pivot_qtr))
width = 0.15
years = pivot_qtr.columns.tolist()
for i, yr in enumerate(years):
    ax.bar(x + i*width, pivot_qtr[yr], width, label=str(yr), color=PALETTE[i % len(PALETTE)])
ax.set_xticks(x + width*len(years)/2)
ax.set_xticklabels(pivot_qtr.index)
ax.set_title("📅 Quarterly Revenue by Year", fontsize=14, fontweight="bold", pad=15)
ax.set_ylabel("Revenue (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
ax.legend(title="Year")
ax.grid(True, axis="y", alpha=0.3)
fig.tight_layout()
save(fig, "06_quarterly_revenue_grouped.png")

# ═══════════════════════════════════════════════════════
# CHART 7: Top Distributors by Revenue (Horizontal Bar)
# ═══════════════════════════════════════════════════════
df_dist = query_to_df("""
    SELECT d.distributor_name, r.region_name,
           SUM(s.revenue) AS total_revenue
    FROM sales s
    JOIN distributors d USING(distributor_id)
    JOIN regions r ON d.region_id = r.region_id
    GROUP BY d.distributor_name, r.region_name
    ORDER BY total_revenue DESC LIMIT 10
""")

fig, ax = plt.subplots(figsize=(12, 6))
colors_dist = [PALETTE[i % len(PALETTE)] for i in range(len(df_dist))]
bars = ax.barh(df_dist["distributor_name"][::-1],
               df_dist["total_revenue"][::-1], color=colors_dist[::-1], height=0.6)
for bar, (_, row) in zip(bars, df_dist[::-1].iterrows()):
    ax.text(bar.get_width() + 200, bar.get_y() + bar.get_height()/2,
            f"{row['region_name']} — ₹{bar.get_width()/1000:.1f}K",
            va="center", fontsize=8.5, color="#c9d1d9")
ax.set_title("🚚 Top 10 Distributors by Revenue", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Total Revenue (₹)")
ax.grid(True, axis="x", alpha=0.3)
fig.tight_layout()
save(fig, "07_top_distributors.png")

# ═══════════════════════════════════════════════════════
# CHART 8: Heatmap — Medicine × Month Sales
# ═══════════════════════════════════════════════════════
df_heat = query_to_df("""
    SELECT m.medicine_name, s.month, SUM(s.quantity_sold) AS qty
    FROM sales s JOIN medicines m USING(medicine_id)
    GROUP BY m.medicine_name, s.month
""")
pivot_heat = df_heat.pivot_table(
    index="medicine_name", columns="month", values="qty", aggfunc="sum"
).fillna(0)
pivot_heat.columns = ["Jan","Feb","Mar","Apr","May","Jun",
                      "Jul","Aug","Sep","Oct","Nov","Dec"][:len(pivot_heat.columns)]

fig, ax = plt.subplots(figsize=(14, 8))
sns.heatmap(pivot_heat, ax=ax, cmap="YlOrRd", linewidths=0.5,
            linecolor="#0d1117", annot=True, fmt=".0f",
            annot_kws={"size": 7}, cbar_kws={"label": "Quantity Sold"})
ax.set_title("🌡️ Medicine × Month Sales Heatmap", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Month")
ax.set_ylabel("")
fig.tight_layout()
save(fig, "08_medicine_month_heatmap.png")

# ═══════════════════════════════════════════════════════
# EDA Summary Statistics
# ═══════════════════════════════════════════════════════
print("\n" + "=" * 55)
print("  EXPLORATORY DATA ANALYSIS — SUMMARY")
print("=" * 55)

df_all = query_to_df("""
    SELECT s.*, m.medicine_name, m.category,
           r.region_name, d.distributor_name
    FROM sales s
    JOIN medicines m USING(medicine_id)
    JOIN regions   r USING(region_id)
    LEFT JOIN distributors d USING(distributor_id)
""")

print(f"\n  Total Records     : {len(df_all):,}")
print(f"  Total Revenue     : ₹{df_all['revenue'].sum():,.2f}")
print(f"  Avg Revenue/Sale  : ₹{df_all['revenue'].mean():,.2f}")
print(f"  Total Qty Sold    : {df_all['quantity_sold'].sum():,}")
print(f"  Unique Medicines  : {df_all['medicine_id'].nunique()}")
print(f"  Unique Regions    : {df_all['region_name'].nunique()}")
print(f"\n  Top Medicine      : {df_all.groupby('medicine_name')['revenue'].sum().idxmax()}")
print(f"  Top Region        : {df_all.groupby('region_name')['revenue'].sum().idxmax()}")
print(f"  Top Category      : {df_all.groupby('category')['revenue'].sum().idxmax()}")

print(f"\n✅ All 8 visualizations saved to /visualizations/")
