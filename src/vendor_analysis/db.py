"""Load the raw data into DuckDB and build the summary tables with the SQL files in sql/."""

from pathlib import Path

import duckdb
import pandas as pd

from . import config


def connect(path: Path | str | None = None, read_only: bool = False) -> duckdb.DuckDBPyConnection:
    """Open the project database (in memory if path is ':memory:')."""
    path = config.DB_PATH if path is None else path
    return duckdb.connect(str(path), read_only=read_only)


def load_raw(con: duckdb.DuckDBPyConnection, raw_dir: Path = config.RAW_DIR) -> dict[str, int]:
    """Create one table per raw dataset from the Parquet files and return their row counts."""
    raw_dir = Path(raw_dir)
    counts = {}
    for table, pattern in config.RAW_TABLES.items():
        source = (raw_dir / pattern).as_posix()
        hive = ", hive_partitioning = false" if "*" in pattern else ""
        con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_parquet('{source}'{hive})")
        counts[table] = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    # Vendor names in the source are padded with spaces
    con.execute("UPDATE purchases SET VendorName = trim(VendorName)")
    con.execute("UPDATE sales SET VendorName = trim(VendorName)")
    con.execute("UPDATE purchase_prices SET VendorName = trim(VendorName)")
    con.execute("UPDATE vendor_invoice SET VendorName = trim(VendorName)")
    return counts


def sql_file(name: str) -> str:
    """Return the text of sql/<name>, e.g. sql_file('03_vendor_summary.sql')."""
    return (config.SQL_DIR / name).read_text(encoding="utf-8")


def list_queries() -> list[str]:
    return sorted(p.name for p in config.SQL_DIR.glob("*.sql"))


def run_query(name: str, con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Run one of the read-only queries in sql/ and return the result."""
    return con.execute(sql_file(name)).df()


def build_summaries(con: duckdb.DuckDBPyConnection) -> None:
    """Build vendor_brand_summary and vendor_summary from the raw tables."""
    con.execute(sql_file("02_vendor_brand_summary.sql"))
    con.execute(sql_file("03_vendor_summary.sql"))


def export_processed(con: duckdb.DuckDBPyConnection, out_dir: Path = config.PROCESSED_DIR) -> list[Path]:
    """Write the summary tables (Parquet for Python, CSV for Power BI / Excel) and the monthly sales."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    tables = {
        "vendor_brand_summary": "SELECT * FROM vendor_brand_summary ORDER BY vendor_number, brand",
        "vendor_summary": "SELECT * FROM vendor_summary ORDER BY sales_dollars DESC",
        "monthly_sales": sql_file("09_monthly_sales.sql"),
        "monthly_vendor_sales": """
            SELECT month(SalesDate) AS month, VendorNo AS vendor_number,
                   SUM(SalesDollars) AS sales_dollars, SUM(SalesQuantity) AS units
            FROM sales GROUP BY 1, 2 ORDER BY 1, 2""",
    }
    for name, query in tables.items():
        df = con.execute(query).df()
        for suffix in ("parquet", "csv"):
            path = out_dir / f"{name}.{suffix}"
            if suffix == "parquet":
                df.to_parquet(path, index=False)
            else:
                df.to_csv(path, index=False)
            written.append(path)
    return written


def load_processed(name: str, processed_dir: Path = config.PROCESSED_DIR) -> pd.DataFrame:
    """Read one of the exported tables, e.g. load_processed('vendor_summary')."""
    return pd.read_parquet(Path(processed_dir) / f"{name}.parquet")
