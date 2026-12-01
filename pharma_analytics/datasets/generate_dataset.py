"""

Fields:
    Medicine_ID, Medicine_Name, Category, Region, Distributor,
    Sales_Date, Month, Year, Quantity_Sold, Unit_Price, Revenue,
    Stock_Available, Reorder_Level, Supplier, Expiry_Date
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# ─────────────────────────────────────────────
# SEED for reproducibility
# ─────────────────────────────────────────────
np.random.seed(42)
random.seed(42)

# ─────────────────────────────────────────────
# Reference Data (Lupin-style pharma company)
# ─────────────────────────────────────────────
medicines = [
    {"id": "MED001", "name": "Paracetamol 500mg",   "category": "Analgesic",      "unit_price": 2.50},
    {"id": "MED002", "name": "Amoxicillin 250mg",   "category": "Antibiotic",     "unit_price": 8.75},
    {"id": "MED003", "name": "Metformin 500mg",      "category": "Antidiabetic",   "unit_price": 5.20},
    {"id": "MED004", "name": "Atorvastatin 10mg",    "category": "Cardiovascular", "unit_price": 12.40},
    {"id": "MED005", "name": "Omeprazole 20mg",      "category": "Gastro",         "unit_price": 6.80},
    {"id": "MED006", "name": "Azithromycin 500mg",   "category": "Antibiotic",     "unit_price": 15.60},
    {"id": "MED007", "name": "Cetirizine 10mg",      "category": "Antiallergic",   "unit_price": 3.90},
    {"id": "MED008", "name": "Losartan 50mg",        "category": "Cardiovascular", "unit_price": 9.30},
    {"id": "MED009", "name": "Pantoprazole 40mg",    "category": "Gastro",         "unit_price": 7.50},
    {"id": "MED010", "name": "Ibuprofen 400mg",      "category": "Analgesic",      "unit_price": 4.20},
    {"id": "MED011", "name": "Amlodipine 5mg",       "category": "Cardiovascular", "unit_price": 6.10},
    {"id": "MED012", "name": "Doxycycline 100mg",    "category": "Antibiotic",     "unit_price": 11.20},
    {"id": "MED013", "name": "Glimepiride 2mg",      "category": "Antidiabetic",   "unit_price": 8.40},
    {"id": "MED014", "name": "Montelukast 10mg",     "category": "Antiallergic",   "unit_price": 14.70},
    {"id": "MED015", "name": "Ranitidine 150mg",     "category": "Gastro",         "unit_price": 4.60},
    {"id": "MED016", "name": "Clopidogrel 75mg",     "category": "Cardiovascular", "unit_price": 18.90},
    {"id": "MED017", "name": "Salbutamol Inhaler",   "category": "Respiratory",    "unit_price": 22.50},
    {"id": "MED018", "name": "Ciprofloxacin 500mg",  "category": "Antibiotic",     "unit_price": 13.80},
    {"id": "MED019", "name": "Vitamin D3 60K IU",    "category": "Supplement",     "unit_price": 9.00},
    {"id": "MED020", "name": "Aspirin 75mg",         "category": "Cardiovascular", "unit_price": 3.50},
]

regions = ["North", "South", "East", "West", "Central"]

distributors = {
    "North":   ["MedCare Pharma", "Northern Health Dist.", "PharmaLink North"],
    "South":   ["SouthMed Traders", "Apex Pharma South", "MedSupply South"],
    "East":    ["EastCare Dist.", "Bengal Pharma Hub", "Eastern MedNet"],
    "West":    ["WestPharma Corp.", "Mumbai Med Dist.", "Sunset Healthcare"],
    "Central": ["Central MedStore", "Heartland Pharma", "Core Health Dist."],
}

suppliers = [
    "Lupin Limited",
    "Sun Pharmaceutical",
    "Cipla Ltd.",
    "Dr. Reddy's Lab",
    "Aurobindo Pharma",
    "Alkem Laboratories",
]

# ─────────────────────────────────────────────
# Date range: Jan 2020 – Dec 2024 (5 years)
# ─────────────────────────────────────────────
start_date = datetime(2020, 1, 1)
end_date   = datetime(2025, 12, 31)

def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))

# Seasonal multiplier — higher sales in winter months (flu season)
def seasonal_factor(month):
    seasonal = {1:1.3, 2:1.2, 3:1.0, 4:0.9, 5:0.85, 6:0.8,
                7:0.8, 8:0.85, 9:0.9, 10:1.0, 11:1.2, 12:1.4}
    return seasonal[month]

# ─────────────────────────────────────────────
# Generate Records
# ─────────────────────────────────────────────
records = []
record_id = 1

for med in medicines:
    for region in regions:
        distributor = random.choice(distributors[region])
        supplier    = random.choice(suppliers)
        reorder_lvl = random.randint(50, 150)

        # ~8 sales records per medicine per region (= 800 rows total)
        for _ in range(8):
            sale_date = random_date(start_date, end_date)
            month     = sale_date.month
            year      = sale_date.year
            season    = seasonal_factor(month)

            base_qty = random.randint(100, 500)
            qty_sold = int(base_qty * season * random.uniform(0.8, 1.2))

            unit_price = med["unit_price"] * random.uniform(0.95, 1.05)
            revenue    = round(qty_sold * unit_price, 2)
            unit_price = round(unit_price, 2)

            stock      = random.randint(20, 600)
            expiry_date = sale_date + timedelta(days=random.randint(180, 730))

            records.append({
                "Sale_ID":         f"SALE{record_id:04d}",
                "Medicine_ID":     med["id"],
                "Medicine_Name":   med["name"],
                "Category":        med["category"],
                "Region":          region,
                "Distributor":     distributor,
                "Supplier":        supplier,
                "Sales_Date":      sale_date.strftime("%Y-%m-%d"),
                "Month":           month,
                "Year":            year,
                "Quantity_Sold":   qty_sold,
                "Unit_Price":      unit_price,
                "Revenue":         revenue,
                "Stock_Available": stock,
                "Reorder_Level":   reorder_lvl,
                "Expiry_Date":     expiry_date.strftime("%Y-%m-%d"),
            })
            record_id += 1

# Shuffle records to simulate real-world ordering
random.shuffle(records)

# ─────────────────────────────────────────────
# Introduce realistic imperfections for preprocessing demo
# ─────────────────────────────────────────────
df = pd.DataFrame(records)

# Add ~3% missing values in non-critical columns
for col in ["Distributor", "Stock_Available", "Expiry_Date"]:
    mask = np.random.choice([True, False], size=len(df), p=[0.03, 0.97])
    df.loc[mask, col] = np.nan

# Add ~10 duplicate rows
dupes = df.sample(10, random_state=1)
df = pd.concat([df, dupes], ignore_index=True)

# Add some inconsistent category casing
df.loc[df.sample(15, random_state=2).index, "Category"] = df.loc[df.sample(15, random_state=2).index, "Category"].str.upper()

print(f"✅ Dataset generated: {len(df)} rows, {len(df.columns)} columns")
print(df.head())

# Save
out_path = os.path.join(os.path.dirname(__file__), "pharma_sales_raw.csv")
df.to_csv(out_path, index=False)
print(f"✅ Saved to: {out_path}")
