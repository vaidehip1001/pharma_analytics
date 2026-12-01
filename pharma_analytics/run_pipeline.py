"""
📦 Master Runner Script
========================
Runs the ENTIRE pipeline in sequence:
  1. Generate Dataset
  2. Preprocess Data
  3. Setup MySQL DB & Load Data
  4. Run EDA & Save Visualizations
  5. Train ML Model & Forecast
  6. Launch Streamlit Dashboard

Usage:
    python run_pipeline.py

Or run steps individually for debugging.
"""

import subprocess
import sys
import os

BASE = os.path.dirname(os.path.abspath(__file__))

def run(script, label):
    print(f"\n{'='*60}")
    print(f"  ▶ {label}")
    print(f"{'='*60}")
    result = subprocess.run(
        [sys.executable, script],
        capture_output=False,
        text=True
    )
    if result.returncode != 0:
        print(f"  ❌ FAILED: {label}")
        sys.exit(1)
    print(f"  ✅ DONE: {label}")

if __name__ == "__main__":
    steps = [
        (os.path.join(BASE, "datasets", "generate_dataset.py"),  "STEP 1: Generate Dataset"),
        (os.path.join(BASE, "datasets", "preprocess.py"),        "STEP 2: Data Preprocessing"),
        (os.path.join(BASE, "utils",    "db_connect.py"),        "STEP 3: MySQL Setup & Data Load"),
        (os.path.join(BASE, "notebooks","eda_analysis.py"),      "STEP 4: EDA & Visualizations"),
        (os.path.join(BASE, "ml",       "demand_forecast.py"),   "STEP 5: ML Demand Forecasting"),
    ]

    for script, label in steps:
        run(script, label)

    print(f"\n{'='*60}")
    print(f"  🎉 PIPELINE COMPLETE!")
    print(f"  🚀 Launching Streamlit Dashboard...")
    print(f"{'='*60}\n")

    dashboard = os.path.join(BASE, "dashboard", "app.py")
    subprocess.run(["streamlit", "run", dashboard])
