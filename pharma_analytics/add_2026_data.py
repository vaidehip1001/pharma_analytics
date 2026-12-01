"""
📦 Add 2026 Data to MySQL Database
=====================================
Generates realistic sales data for Jan–Jun 2026
and inserts it into the existing pharma_analytics database.

HOW IT WORKS:
1. Connects to MySQL pharma_analytics database
2. Fetches existing medicines, regions, distributors, suppliers
3. Generates new sale records for 2026 (Jan–Jun)
4. Inserts into sales and inventory tables
5. Prints summary of what was added

Run: python add_2026_data.py
"""

import mysql.connector
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# ─────────────────────────────────────────────
# MySQL Config (XAMPP)
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "",
    "database": "pharma_analytics",
    "charset":  "utf8mb4",
}

np.random.seed(2026)
random.seed(2026)

# Seasonal multiplier
def seasonal_factor(month):
    seasonal = {1:1.3, 2:1.2, 3:1.0, 4:0.9, 5:0.85, 6:0.8,
                7:0.8, 8:0.85, 9:0.9, 10:1.0, 11:1.2, 12:1.4}
    return seasonal[month]

def get_quarter(month):
    return {1:"Q1",2:"Q1",3:"Q1",
            4:"Q2",5:"Q2",6:"Q2",
            7:"Q3",8:"Q3",9:"Q3",
            10:"Q4",11:"Q4",12:"Q4"}[month]

print("=" * 55)
print("  ADDING 2026 DATA TO DATABASE")
print("=" * 55)

conn = mysql.connector.connect(**DB_CONFIG)
cur  = conn.cursor()

# ─────────────────────────────────────────────
# Fetch existing reference data
# ─────────────────────────────────────────────
cur.execute("SELECT medicine_id, unit_price FROM medicines")
medicines = cur.fetchall()   # [(medicine_id, unit_price), ...]

cur.execute("SELECT region_id, region_name FROM regions")
regions = cur.fetchall()     # [(region_id, region_name), ...]

cur.execute("SELECT distributor_id, region_id FROM distributors")
distributors = cur.fetchall()  # [(dist_id, region_id), ...]

# Build distributor map: region_id → [distributor_ids]
dist_by_region = {}
for did, rid in distributors:
    dist_by_region.setdefault(rid, []).append(did)

# Get last Sale_ID number to continue sequence
cur.execute("SELECT sale_id FROM sales ORDER BY sale_id DESC LIMIT 1")
last_sale = cur.fetchone()
if last_sale:
    last_num = int(last_sale[0].replace("SALE",""))
else:
    last_num = 0

print(f"\n  Last Sale_ID in DB: SALE{last_num:04d}")
print(f"  New records will start from: SALE{last_num+1:04d}")

# ─────────────────────────────────────────────
# Generate 2026 data — Jan to Jun 2026
# ─────────────────────────────────────────────
MONTHS_2026 = [1, 2, 3, 4, 5, 6]  # Jan to Jun 2026
YEAR = 2026

records_added = 0
inv_added     = 0
sale_num      = last_num + 1

for med_id, unit_price in medicines:
    for region_id, region_name in regions:

        # Pick a random distributor for this region
        dists = dist_by_region.get(region_id, [None])
        dist_id = random.choice(dists)

        for month in MONTHS_2026:
            season   = seasonal_factor(month)
            quarter  = get_quarter(month)

            # Random sale date within the month
            day      = random.randint(1, 28)
            sale_date = datetime(YEAR, month, day)

            # Quantity with growth factor (2026 = 5% more than 2024)
            base_qty = random.randint(100, 500)
            qty      = int(base_qty * season * random.uniform(0.8, 1.2) * 1.05)

            price    = float(unit_price) * random.uniform(0.95, 1.05)
            price    = round(price, 2)
            revenue  = round(qty * price, 2)

            stock    = random.randint(20, 600)
            reorder  = random.randint(50, 150)
            status   = "Low Stock" if stock <= reorder else "Adequate"
            expiry   = sale_date + timedelta(days=random.randint(180, 730))

            sale_id  = f"SALE{sale_num:04d}"

            try:
                # Insert into sales
                cur.execute("""
                    INSERT IGNORE INTO sales
                    (sale_id, medicine_id, region_id, distributor_id,
                     sales_date, month, year, quarter,
                     quantity_sold, unit_price, revenue)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (sale_id, med_id, region_id, dist_id,
                      sale_date.strftime("%Y-%m-%d"), month, YEAR,
                      quarter, qty, price, revenue))
                records_added += 1

                # Insert into inventory
                cur.execute("""
                    INSERT IGNORE INTO inventory
                    (sale_id, medicine_id, stock_available,
                     reorder_level, stock_status, expiry_date)
                    VALUES (%s,%s,%s,%s,%s,%s)
                """, (sale_id, med_id, stock, reorder, status,
                      expiry.strftime("%Y-%m-%d")))
                inv_added += 1

            except Exception as e:
                print(f"  ⚠ Skipped {sale_id}: {e}")

            sale_num += 1

conn.commit()
cur.close()
conn.close()

print(f"\n  ✅ Sales records added   : {records_added}")
print(f"  ✅ Inventory records added: {inv_added}")
print(f"  ✅ Year covered           : 2026 (Jan – Jun)")
print(f"  ✅ Last Sale_ID           : SALE{sale_num-1:04d}")
print(f"\n{'='*55}")
print(f"  2026 DATA ADDED SUCCESSFULLY!")
print(f"{'='*55}")
print(f"\n  ➡ Refresh your dashboard at localhost:8501")
print(f"  ➡ Select 2026 in the Year filter to see new data!")
