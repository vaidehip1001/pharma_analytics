"""
📦 PART 2: Data Preprocessing
===============================
Cleans the raw pharma_sales_raw.csv dataset:
  - Removes duplicate records
  - Handles missing values
  - Fixes inconsistent category casing
  - Converts date columns to proper datetime format
  - Converts data types (int, float)
  - Validates and corrects revenue calculations
  - Saves cleaned dataset as pharma_sales_cleaned.csv

Run this AFTER generate_dataset.py
"""

import pandas as pd
import numpy as np
import os

# ─────────────────────────────────────────────
# Load Raw Data
# ─────────────────────────────────────────────
raw_path     = os.path.join(os.path.dirname(__file__), "pharma_sales_raw.csv")
cleaned_path = os.path.join(os.path.dirname(__file__), "pharma_sales_cleaned.csv")

print("=" * 55)
print("  PHARMACEUTICAL DATA PREPROCESSING PIPELINE")
print("=" * 55)

df = pd.read_csv(raw_path)
print(f"\n📂 Raw dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")

# ─────────────────────────────────────────────
# Step 1: Remove Duplicates
# ─────────────────────────────────────────────
before = len(df)
df.drop_duplicates(subset=["Sale_ID"], keep="first", inplace=True)
after = len(df)
print(f"\n[1] Removed Duplicates: {before - after} rows removed → {after} rows remaining")

# ─────────────────────────────────────────────
# Step 2: Handle Missing Values
# ─────────────────────────────────────────────
print(f"\n[2] Missing Values Before Imputation:")
print(df.isnull().sum()[df.isnull().sum() > 0])

# Fill missing Distributor with "Unknown Distributor"
df["Distributor"].fillna("Unknown Distributor", inplace=True)

# Fill missing Stock_Available with median stock of that medicine
df["Stock_Available"] = df.groupby("Medicine_ID")["Stock_Available"].transform(
    lambda x: x.fillna(x.median())
)

# Fill remaining Stock_Available with overall median
df["Stock_Available"].fillna(df["Stock_Available"].median(), inplace=True)

# Fill missing Expiry_Date with 1 year from Sales_Date
df["Sales_Date"]  = pd.to_datetime(df["Sales_Date"])
df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"])
mask = df["Expiry_Date"].isnull()
df.loc[mask, "Expiry_Date"] = df.loc[mask, "Sales_Date"] + pd.DateOffset(years=1)

print(f"\n[2] Missing Values After Imputation:")
missing_after = df.isnull().sum()[df.isnull().sum() > 0]
print(missing_after if len(missing_after) > 0 else "  ✅ No missing values!")

# ─────────────────────────────────────────────
# Step 3: Fix Inconsistent Category Casing
# ─────────────────────────────────────────────
before_unique = df["Category"].nunique()
df["Category"] = df["Category"].str.strip().str.title()
after_unique  = df["Category"].nunique()
print(f"\n[3] Category standardized: {before_unique} → {after_unique} unique values")
print(f"    Categories: {sorted(df['Category'].unique())}")

# ─────────────────────────────────────────────
# Step 4: Convert Data Types
# ─────────────────────────────────────────────
df["Quantity_Sold"]   = df["Quantity_Sold"].astype(int)
df["Stock_Available"] = df["Stock_Available"].astype(int)
df["Reorder_Level"]   = df["Reorder_Level"].astype(int)
df["Unit_Price"]      = df["Unit_Price"].astype(float).round(2)
df["Revenue"]         = df["Revenue"].astype(float).round(2)
df["Month"]           = df["Month"].astype(int)
df["Year"]            = df["Year"].astype(int)
print(f"\n[4] Data types converted successfully")

# ─────────────────────────────────────────────
# Step 5: Validate Revenue Calculation
# ─────────────────────────────────────────────
df["Revenue_Check"] = (df["Quantity_Sold"] * df["Unit_Price"]).round(2)
mismatch = (df["Revenue"] != df["Revenue_Check"]).sum()
if mismatch > 0:
    print(f"\n[5] Revenue mismatch found in {mismatch} rows — correcting...")
    df["Revenue"] = df["Revenue_Check"]
else:
    print(f"\n[5] Revenue validation: ✅ All values consistent")
df.drop(columns=["Revenue_Check"], inplace=True)

# ─────────────────────────────────────────────
# Step 6: Add Derived Columns
# ─────────────────────────────────────────────
df["Month_Name"]    = df["Sales_Date"].dt.strftime("%B")
df["Quarter"]       = df["Sales_Date"].dt.quarter.map({1:"Q1",2:"Q2",3:"Q3",4:"Q4"})
df["Stock_Status"]  = df.apply(
    lambda r: "Low Stock" if r["Stock_Available"] <= r["Reorder_Level"] else "Adequate",
    axis=1
)
print(f"\n[6] Derived columns added: Month_Name, Quarter, Stock_Status")

# ─────────────────────────────────────────────
# Step 7: Final Summary
# ─────────────────────────────────────────────
print(f"\n{'='*55}")
print(f"  PREPROCESSING COMPLETE")
print(f"{'='*55}")
print(f"  Rows:     {df.shape[0]}")
print(f"  Columns:  {df.shape[1]}")
print(f"  Date Range: {df['Sales_Date'].min().date()} → {df['Sales_Date'].max().date()}")
print(f"  Medicines: {df['Medicine_ID'].nunique()}")
print(f"  Regions:   {df['Region'].nunique()}")
print(f"  Revenue:   ₹{df['Revenue'].sum():,.2f}")
print(f"\nSample cleaned data:")
print(df.head(3).to_string())

df["Sales_Date"]  = df["Sales_Date"].dt.strftime("%Y-%m-%d")
df["Expiry_Date"] = df["Expiry_Date"].dt.strftime("%Y-%m-%d")

df.to_csv(cleaned_path, index=False)
print(f"\n✅ Cleaned dataset saved to: {cleaned_path}")
