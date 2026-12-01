"""
📦 PART 5: Machine Learning — Demand Forecasting
==================================================
Uses Linear Regression to forecast future medicine demand
based on historical monthly sales data.

Pipeline:
  1. Load monthly aggregated sales from MySQL
  2. Feature engineering (time features)
  3. Train/Test split (80/20)
  4. Train Linear Regression model
  5. Evaluate: MAE, MSE, RMSE, R² Score
  6. Predict next 6 months
  7. Save comparison chart and model metrics

Run AFTER eda_analysis.py
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (mean_absolute_error,
                             mean_squared_error, r2_score)
from sklearn.preprocessing import StandardScaler
import joblib, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.db_connect import query_to_df

VIZ_DIR = os.path.join(os.path.dirname(__file__), "..", "visualizations")
ML_DIR  = os.path.join(os.path.dirname(__file__))
os.makedirs(VIZ_DIR, exist_ok=True)

print("=" * 55)
print("  DEMAND FORECASTING — LINEAR REGRESSION")
print("=" * 55)

# ─────────────────────────────────────────────
# 1. Load monthly sales data
# ─────────────────────────────────────────────
df = query_to_df("""
    SELECT year, month,
           SUM(quantity_sold) AS total_qty,
           SUM(revenue)       AS total_revenue
    FROM sales
    GROUP BY year, month
    ORDER BY year, month
""")

df["period_num"] = (df["year"] - df["year"].min()) * 12 + df["month"]
df["month_sin"]  = np.sin(2 * np.pi * df["month"] / 12)
df["month_cos"]  = np.cos(2 * np.pi * df["month"] / 12)
df["year_norm"]  = (df["year"] - df["year"].min()) / 4   # normalize 0-1

print(f"\n  Records loaded: {len(df)} months of data")
print(f"  Range: {df['year'].min()}-{df['month'].min():02d} → {df['year'].max()}-{df['month'].max():02d}")

# ─────────────────────────────────────────────
# 2. Features & Target
# ─────────────────────────────────────────────
FEATURES = ["period_num", "month_sin", "month_cos", "year_norm"]
TARGET   = "total_qty"

X = df[FEATURES].values
y = df[TARGET].values

# ─────────────────────────────────────────────
# 3. Train/Test Split (80/20, no shuffle — time series)
# ─────────────────────────────────────────────
split = int(len(X) * 0.8)
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]

scaler   = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

print(f"\n  Train size: {len(X_train)} months | Test size: {len(X_test)} months")

# ─────────────────────────────────────────────
# 4. Train Linear Regression
# ─────────────────────────────────────────────
model = LinearRegression()
model.fit(X_train_s, y_train)
print(f"\n  ✅ Model trained — Intercept: {model.intercept_:.2f}")

# ─────────────────────────────────────────────
# 5. Evaluate on Test Set
# ─────────────────────────────────────────────
y_pred = model.predict(X_test_s)
y_pred = np.maximum(y_pred, 0)  # no negative predictions

mae  = mean_absolute_error(y_test, y_pred)
mse  = mean_squared_error(y_test, y_pred)
rmse = np.sqrt(mse)
r2   = r2_score(y_test, y_pred)

print(f"\n  📊 MODEL EVALUATION METRICS")
print(f"  {'─'*40}")
print(f"  MAE  (Mean Absolute Error)    : {mae:>10.2f}")
print(f"  MSE  (Mean Squared Error)     : {mse:>10.2f}")
print(f"  RMSE (Root Mean Square Error) : {rmse:>10.2f}")
print(f"  R²   Score                    : {r2:>10.4f}")

# ─────────────────────────────────────────────
# 6. Forecast next 6 months
# ─────────────────────────────────────────────
last_year  = int(df["year"].max())
last_month = int(df["month"].max())
last_period = int(df["period_num"].max())
year_base   = int(df["year"].min())

future_rows = []
for i in range(1, 7):
    m = (last_month + i - 1) % 12 + 1
    y_yr = last_year + (last_month + i - 1) // 12
    p  = last_period + i
    future_rows.append({
        "period_num": p,
        "month_sin":  np.sin(2 * np.pi * m / 12),
        "month_cos":  np.cos(2 * np.pi * m / 12),
        "year_norm":  (y_yr - year_base) / 4,
        "month": m,
        "year":  y_yr
    })

df_future = pd.DataFrame(future_rows)
X_future  = scaler.transform(df_future[FEATURES].values)
df_future["predicted_qty"] = np.maximum(model.predict(X_future), 0).astype(int)
df_future["predicted_revenue"] = (df_future["predicted_qty"] * 7.5).round(2)  # avg unit price

print(f"\n  📅 NEXT 6 MONTHS DEMAND FORECAST")
print(f"  {'─'*40}")
for _, row in df_future.iterrows():
    print(f"  {int(row['year'])}-{int(row['month']):02d}  →  {int(row['predicted_qty']):,} units")

# ─────────────────────────────────────────────
# 7. Save model & metrics
# ─────────────────────────────────────────────
joblib.dump(model,  os.path.join(ML_DIR, "demand_model.pkl"))
joblib.dump(scaler, os.path.join(ML_DIR, "scaler.pkl"))

metrics = {
    "MAE": round(mae, 2),
    "MSE": round(mse, 2),
    "RMSE": round(rmse, 2),
    "R2": round(r2, 4),
    "forecast": df_future[["year","month","predicted_qty","predicted_revenue"]].to_dict("records")
}
import json
with open(os.path.join(ML_DIR, "model_metrics.json"), "w") as f:
    json.dump(metrics, f, indent=2)
df_future.to_csv(os.path.join(ML_DIR, "forecast_results.csv"), index=False)

print(f"\n  ✅ Model saved: demand_model.pkl")
print(f"  ✅ Metrics saved: model_metrics.json")
print(f"  ✅ Forecast CSV saved: forecast_results.csv")

# ─────────────────────────────────────────────
# 8. Comparison Chart — Actual vs Predicted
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
})

# Full prediction over all historical data
X_all_s   = scaler.transform(X)
y_all_pred = np.maximum(model.predict(X_all_s), 0)

fig, axes = plt.subplots(2, 1, figsize=(14, 10))

# ── Panel 1: Actual vs Predicted (historical)
axes[0].plot(df["period_num"], y, color="#58a6ff", lw=2, label="Actual Sales", marker="o", ms=3)
axes[0].plot(df["period_num"], y_all_pred, color="#f85149", lw=2,
             linestyle="--", label="Predicted (LR)", marker="s", ms=3)
axes[0].axvline(df["period_num"].iloc[split], color="#d29922", lw=1.5,
                linestyle=":", label="Train/Test Split")
axes[0].set_title("🤖 Linear Regression — Actual vs Predicted Demand", fontsize=13, fontweight="bold")
axes[0].set_xlabel("Month Period")
axes[0].set_ylabel("Quantity Sold")
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# ── Panel 2: Historical + Forecast
hist_periods = df["period_num"].tolist()
hist_qty     = y.tolist()
fut_periods  = df_future["period_num"].tolist()
fut_qty      = df_future["predicted_qty"].tolist()

axes[1].plot(hist_periods, hist_qty, color="#58a6ff", lw=2, label="Historical Sales")
axes[1].fill_between(hist_periods, hist_qty, alpha=0.1, color="#58a6ff")
axes[1].plot(fut_periods, fut_qty, color="#3fb950", lw=2.5,
             linestyle="--", marker="D", ms=6, label="Forecasted (Next 6 Months)")
axes[1].fill_between(fut_periods, fut_qty, alpha=0.15, color="#3fb950")
axes[1].axvline(hist_periods[-1], color="#d29922", lw=1.5,
                linestyle=":", label="Forecast Start")

# Annotate forecast points
for fp, fq in zip(fut_periods, fut_qty):
    axes[1].annotate(f"{fq:,}", xy=(fp, fq), xytext=(0, 10),
                     textcoords="offset points", fontsize=8,
                     color="#3fb950", ha="center")

axes[1].set_title(f"📅 6-Month Demand Forecast | R²={r2:.4f} | RMSE={rmse:.0f}",
                  fontsize=13, fontweight="bold")
axes[1].set_xlabel("Month Period")
axes[1].set_ylabel("Quantity Sold")
axes[1].legend()
axes[1].grid(True, alpha=0.3)

fig.tight_layout(pad=3)
chart_path = os.path.join(VIZ_DIR, "09_demand_forecast.png")
fig.savefig(chart_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.close(fig)

print(f"  ✅ Forecast chart saved: 09_demand_forecast.png")
print(f"\n{'='*55}")
print(f"  FORECASTING COMPLETE ✅")
print(f"{'='*55}")
