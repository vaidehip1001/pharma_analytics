"""
📦 PART 3B: Database Connection & Loader
==========================================
Connects to MySQL (XAMPP), creates the schema,
and loads the cleaned CSV data into normalized tables.

MySQL Config (XAMPP defaults):
    Host:     localhost
    Port:     3306
    User:     root
    Password: (empty)
    Database: pharma_analytics
"""

import pandas as pd
import mysql.connector
from mysql.connector import Error
import os
import sys

# ─────────────────────────────────────────────
# MySQL Configuration (XAMPP defaults)
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "",          # XAMPP default = empty
    "charset":  "utf8mb4",
}
DB_NAME = "pharma_analytics"

# ─────────────────────────────────────────────
# Connect to MySQL
# ─────────────────────────────────────────────
def get_connection(database=None):
    cfg = DB_CONFIG.copy()
    if database:
        cfg["database"] = database
    try:
        conn = mysql.connector.connect(**cfg)
        return conn
    except Error as e:
        print(f"❌ MySQL Connection Error: {e}")
        sys.exit(1)

# ─────────────────────────────────────────────
# Create Database & Tables from schema.sql
# ─────────────────────────────────────────────
def setup_database():
    print("=" * 55)
    print("  DATABASE SETUP")
    print("=" * 55)

    conn = get_connection()
    cur  = conn.cursor()

    # Read and execute schema
    schema_path = os.path.join(os.path.dirname(__file__), "..", "sql", "schema.sql")
    with open(schema_path, "r") as f:
        raw_sql = f.read()

    # Filter only CREATE/USE statements (skip comments and BI queries)
    statements = []
    current = []
    for line in raw_sql.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or not stripped:
            continue
        current.append(line)
        if stripped.endswith(";"):
            stmt = "\n".join(current).strip()
            if stmt:
                statements.append(stmt)
            current = []

    for stmt in statements:
        try:
            cur.execute(stmt)
            conn.commit()
        except Error as e:
            if "already exists" in str(e).lower():
                pass  # OK — idempotent
            else:
                print(f"  ⚠ SQL Warning: {e}")

    cur.close()
    conn.close()
    print(f"  ✅ Database '{DB_NAME}' and tables created successfully")

# ─────────────────────────────────────────────
# Load cleaned CSV into MySQL tables
# ─────────────────────────────────────────────
def load_data():
    cleaned_path = os.path.join(os.path.dirname(__file__), "..", "datasets", "pharma_sales_cleaned.csv")
    df = pd.read_csv(cleaned_path)
    print(f"\n  📂 Loaded cleaned CSV: {len(df)} rows")

    conn = get_connection(database=DB_NAME)
    cur  = conn.cursor()

    # ── Insert Regions ─────────────────────────
    regions = df["Region"].unique()
    zone_map = {"North":"North Zone","South":"South Zone","East":"East Zone",
                "West":"West Zone","Central":"Central Zone"}
    for r in regions:
        cur.execute(
            "INSERT IGNORE INTO regions (region_name, zone) VALUES (%s, %s)",
            (r, zone_map.get(r, "Unknown"))
        )
    conn.commit()
    print(f"  ✅ Regions loaded: {len(regions)}")

    # ── Fetch region_id map ─────────────────────
    cur.execute("SELECT region_id, region_name FROM regions")
    region_map = {name: rid for rid, name in cur.fetchall()}

    # ── Insert Suppliers ───────────────────────
    suppliers = df["Supplier"].unique()
    for s in suppliers:
        cur.execute(
            "INSERT IGNORE INTO suppliers (supplier_name) VALUES (%s)", (s,)
        )
    conn.commit()
    print(f"  ✅ Suppliers loaded: {len(suppliers)}")

    cur.execute("SELECT supplier_id, supplier_name FROM suppliers")
    supplier_map = {name: sid for sid, name in cur.fetchall()}

    # ── Insert Medicines ───────────────────────
    med_df = df.drop_duplicates(subset=["Medicine_ID"])[
        ["Medicine_ID","Medicine_Name","Category","Unit_Price","Supplier"]
    ]
    for _, row in med_df.iterrows():
        cur.execute(
            """INSERT IGNORE INTO medicines
               (medicine_id, medicine_name, category, unit_price, supplier_id)
               VALUES (%s, %s, %s, %s, %s)""",
            (row["Medicine_ID"], row["Medicine_Name"], row["Category"],
             float(row["Unit_Price"]), supplier_map.get(row["Supplier"]))
        )
    conn.commit()
    print(f"  ✅ Medicines loaded: {len(med_df)}")

    # ── Insert Distributors ────────────────────
    dist_df = df.dropna(subset=["Distributor"]).drop_duplicates(
        subset=["Distributor","Region"])[["Distributor","Region"]]
    for _, row in dist_df.iterrows():
        dist_name = str(row["Distributor"]).strip()
        if dist_name.lower() == "nan" or not dist_name:
            continue
        rid = region_map.get(row["Region"])
        cur.execute(
            "INSERT IGNORE INTO distributors (distributor_name, region_id) VALUES (%s, %s)",
            (dist_name, rid)
        )
    conn.commit()

    cur.execute("SELECT distributor_id, distributor_name FROM distributors")
    dist_map = {name: did for did, name in cur.fetchall()}
    print(f"  ✅ Distributors loaded: {len(dist_map)}")

    # ── Insert Sales & Inventory ───────────────
    sales_count = 0
    inv_count   = 0
    for _, row in df.iterrows():
        rid = region_map.get(row["Region"])
        dist_val = str(row.get("Distributor","")).strip()
        did = dist_map.get(dist_val) if dist_val.lower() != "nan" else None

        try:
            cur.execute(
                """INSERT IGNORE INTO sales
                   (sale_id, medicine_id, region_id, distributor_id,
                    sales_date, month, year, quarter, quantity_sold, unit_price, revenue)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (row["Sale_ID"], row["Medicine_ID"], rid, did,
                 row["Sales_Date"], int(row["Month"]), int(row["Year"]),
                 row["Quarter"], int(row["Quantity_Sold"]),
                 float(row["Unit_Price"]), float(row["Revenue"]))
            )
            sales_count += 1

            cur.execute(
                """INSERT IGNORE INTO inventory
                   (sale_id, medicine_id, stock_available, reorder_level,
                    stock_status, expiry_date)
                   VALUES (%s,%s,%s,%s,%s,%s)""",
                (row["Sale_ID"], row["Medicine_ID"],
                 int(row["Stock_Available"]), int(row["Reorder_Level"]),
                 row["Stock_Status"], row.get("Expiry_Date"))
            )
            inv_count += 1
        except Error as e:
            pass  # skip duplicate PKs

    conn.commit()
    cur.close()
    conn.close()
    print(f"  ✅ Sales records loaded: {sales_count}")
    print(f"  ✅ Inventory records loaded: {inv_count}")
    print(f"\n{'='*55}")
    print(f"  DATABASE LOADING COMPLETE ✅")
    print(f"{'='*55}")


# ─────────────────────────────────────────────
# Reusable: fetch any SQL query as DataFrame
# ─────────────────────────────────────────────
def query_to_df(sql, params=None):
    conn = get_connection(database=DB_NAME)
    df   = pd.read_sql(sql, conn, params=params)
    conn.close()
    return df


if __name__ == "__main__":
    setup_database()
    load_data()
