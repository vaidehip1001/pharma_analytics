# 💊 Pharmaceutical Sales & Demand Analysis System

> **Simulating how Lupin Limited uses data analytics, machine learning, and business intelligence to drive pharmaceutical sales decisions.**

---

## 📌 Project Overview

A complete end-to-end Data Science project covering:
- 📦 **Dataset Generation** — 800+ row realistic pharma sales dataset
- 🧹 **Data Preprocessing** — Cleaning, imputation, type casting, validation
- 🗄️ **MySQL Database** — Normalized relational schema with 6 tables
- 📊 **EDA & Visualization** — 9 professional dark-themed charts
- 🤖 **ML Forecasting** — Linear Regression demand prediction (6 months)
- 🎛️ **Streamlit Dashboard** — Interactive 5-page business analytics UI

---

## 🏗️ Project Structure

```
pharma_analytics/
├── datasets/
│   ├── generate_dataset.py      # Synthetic data generator
│   ├── preprocess.py            # Data cleaning pipeline
│   ├── pharma_sales_raw.csv     # Raw dataset (generated)
│   └── pharma_sales_cleaned.csv # Cleaned dataset
├── sql/
│   └── schema.sql               # MySQL schema + 8 BI queries
├── utils/
│   └── db_connect.py            # MySQL connection & data loader
├── notebooks/
│   └── eda_analysis.py          # EDA + 8 visualizations
├── ml/
│   ├── demand_forecast.py       # Linear Regression forecasting
│   ├── demand_model.pkl         # Trained model (after run)
│   ├── scaler.pkl               # Feature scaler
│   ├── model_metrics.json       # MAE, MSE, RMSE, R²
│   └── forecast_results.csv     # 6-month predictions
├── visualizations/              # Saved chart PNG files
├── dashboard/
│   └── app.py                   # Streamlit dashboard
├── run_pipeline.py              # Master runner (all steps)
├── requirements.txt
└── README.md
```

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| **Python 3.x** | Core programming language |
| **Pandas / NumPy** | Data manipulation & analysis |
| **Matplotlib / Seaborn** | Static visualizations |
| **Scikit-learn** | Machine Learning (Linear Regression) |
| **MySQL (XAMPP)** | Relational database |
| **mysql-connector-python** | Python–MySQL bridge |
| **Streamlit** | Interactive dashboard |
| **Plotly** | Interactive charts in dashboard |

---

## 📊 Dataset Description

| Field | Description |
|---|---|
| Sale_ID | Unique transaction identifier |
| Medicine_ID | Product code (MED001–MED020) |
| Medicine_Name | Drug name and dosage |
| Category | Therapeutic category (Analgesic, Antibiotic, etc.) |
| Region | Geographic zone (North/South/East/West/Central) |
| Distributor | Distribution partner name |
| Supplier | Manufacturer (Lupin, Cipla, Sun Pharma, etc.) |
| Sales_Date | Transaction date (2020–2024) |
| Month / Year | Time period |
| Quantity_Sold | Units sold per transaction |
| Unit_Price | Price per unit (₹) |
| Revenue | Total revenue = Qty × Price |
| Stock_Available | Current inventory units |
| Reorder_Level | Minimum stock threshold |
| Expiry_Date | Product expiry date |

**20 medicines × 5 regions × 8 records = 800 rows**

---

## 🚀 Installation & Setup

### 1. Prerequisites
- Python 3.9+
- XAMPP (MySQL running on port 3306)

### 2. Install Dependencies
```bash
cd pharma_analytics
pip install -r requirements.txt
```

### 3. Start MySQL
Open XAMPP Control Panel → Click **Start** next to MySQL

### 4. Run Full Pipeline
```bash
python run_pipeline.py
```

This automatically runs all 5 steps and launches the dashboard.

### 5. Or Run Steps Individually
```bash
python datasets/generate_dataset.py   # Step 1: Generate data
python datasets/preprocess.py         # Step 2: Clean data
python utils/db_connect.py            # Step 3: Load to MySQL
python notebooks/eda_analysis.py      # Step 4: EDA + charts
python ml/demand_forecast.py          # Step 5: ML model
streamlit run dashboard/app.py        # Step 6: Dashboard
```

---

## 🗄️ Database Schema

```
regions ──────────┐
                  ↓
suppliers → medicines ←── sales ←── inventory
                          ↑
distributors ─────────────┘
```

**Tables:**
- `regions` — 5 geographic zones
- `suppliers` — 6 pharma manufacturers
- `medicines` — 20 products (FK: supplier)
- `distributors` — regional distribution partners (FK: region)
- `sales` — transaction records (FK: medicine, region, distributor)
- `inventory` — stock levels (FK: medicine, sale)

---

## 📊 SQL Business Queries

1. Top 10 best-selling medicines by revenue
2. Region-wise total revenue & transactions
3. Monthly revenue trend (2020–2024)
4. Category-wise performance analysis
5. Low-stock medicines (below reorder level)
6. Top distributor performance
7. Quarterly seasonal revenue
8. Medicines expiring within 90 days

---

## 🤖 Machine Learning — Demand Forecasting

**Algorithm:** Linear Regression  
**Features:** Time period index, Sine/Cosine seasonality encoding, Year normalization  
**Target:** Monthly total quantity sold  
**Split:** 80% train / 20% test (chronological)

**Evaluation Metrics:**
- MAE — Mean Absolute Error
- MSE — Mean Squared Error
- RMSE — Root Mean Squared Error
- R² — Coefficient of Determination

**Output:** 6-month demand forecast with predicted revenue

---

## 🎛️ Dashboard Pages

| Page | Content |
|---|---|
| 🏠 Overview | KPI cards, revenue trend, category pie, region bar |
| 📊 Sales Analytics | Top medicines, monthly trends, region heatmap, category drill-down |
| 📦 Inventory | Stock levels, low stock alerts, expiry tracking |
| 🤖 Forecasting | ML metrics, 6-month prediction chart, forecast table |
| 🗄️ SQL Explorer | Live query executor with auto-visualization |

---

## 👥 Project Team
Pharmaceutical Analytics — Data Science Project  
Simulated for: **Lupin Limited**  
Academic Year: 2024–2025
