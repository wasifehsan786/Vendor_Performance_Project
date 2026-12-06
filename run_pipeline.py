"""
Build everything from the raw data with one command:

    python run_pipeline.py              # load data, build tables, validate, export, run notebooks
    python run_pipeline.py --no-notebooks

Steps:
  1. Load the six raw tables (data/raw, Parquet) into a DuckDB database (data/vendor.duckdb)
  2. Build the summary tables with the SQL in sql/02 and sql/03
  3. Run the data checks (src/vendor_analysis/validate.py); stop if any fails
  4. Export the summary tables to data/processed (Parquet + CSV for Power BI)
  5. Run notebooks 01-03, which regenerate the charts in images/
"""

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from vendor_analysis import config, db, validate  # noqa: E402

NOTEBOOKS = [
    "01_data_overview_and_quality.ipynb",
    "02_sql_build_summary.ipynb",
    "03_vendor_performance_analysis.ipynb",
]


def run_notebooks() -> None:
    import nbformat
    from nbclient import NotebookClient

    for name in NOTEBOOKS:
        path = ROOT / "notebooks" / name
        start = time.time()
        nb = nbformat.read(path, as_version=4)
        NotebookClient(nb, timeout=1800, kernel_name="python3",
                       resources={"metadata": {"path": str(path.parent)}}).execute()
        nbformat.write(nb, path)
        print(f"  ran {name} ({time.time() - start:.0f}s)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-notebooks", action="store_true", help="skip step 5")
    args = parser.parse_args()

    start = time.time()
    config.DB_PATH.unlink(missing_ok=True)
    con = db.connect()

    print("1. Loading raw data ...")
    for table, n in db.load_raw(con).items():
        print(f"  {table:<16} {n:>12,} rows")

    print("2. Building summary tables ...")
    db.build_summaries(con)

    print("3. Validating ...")
    report = validate.run(con)
    print(report)
    if not report.ok:
        sys.exit("Validation failed: fix the data before continuing.")

    print("4. Exporting to data/processed ...")
    for path in db.export_processed(con):
        print(f"  {path.relative_to(ROOT)}")
    con.close()

    if not args.no_notebooks:
        print("5. Running notebooks ...")
        run_notebooks()

    print(f"Done in {time.time() - start:.0f}s.")


if __name__ == "__main__":
    main()
