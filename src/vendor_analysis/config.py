"""Paths and analysis settings, kept in one place so notebooks, scripts and the dashboard agree."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
IMAGES_DIR = PROJECT_ROOT / "images"
DB_PATH = PROJECT_ROOT / "data" / "vendor.duckdb"   # built by run_pipeline.py, not committed

# Raw tables and the files they are read from (sales is split into one Parquet file per month)
RAW_TABLES = {
    "purchases": "purchases.parquet",
    "sales": "sales/*/*.parquet",
    "purchase_prices": "purchase_prices.parquet",
    "vendor_invoice": "vendor_invoice.parquet",
    "begin_inventory": "begin_inventory.parquet",
    "end_inventory": "end_inventory.parquet",
}

# Expected row counts of the raw data (checked by validate.py)
EXPECTED_ROWS = {
    "purchases": 2_372_474,
    "sales": 12_825_363,
    "purchase_prices": 12_261,
    "vendor_invoice": 5_543,
    "begin_inventory": 206_529,
    "end_inventory": 224_489,
}

DAYS_IN_PERIOD = 366  # 2024 is a leap year; the data covers 1 Jan to 31 Dec 2024

# RQ1: brands with low sales but high margin (shares of all brands that sold anything)
LOW_SALES_QUANTILE = 0.15
HIGH_MARGIN_QUANTILE = 0.85

# Inventory: stock that would take longer than this to sell at the 2024 rate is "slow-moving"
SLOW_MOVING_DAYS = 180

# Vendor comparisons ignore vendors this small, whose ratios are noise
MIN_VENDOR_SALES = 10_000
