"""
Convert the six original CSV files (2 GB) into compressed Parquet (about 190 MB) in data/raw.

    python scripts/convert_csv_to_parquet.py path/to/csv_folder

Only needed if you start from the original CSVs; the repository already contains the Parquet files.
Sales are split into one file per month so that every file stays under GitHub's 100 MB limit.
"""

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw"
TABLES = ["purchases", "sales", "purchase_prices", "vendor_invoice", "begin_inventory", "end_inventory"]


def main(csv_dir: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    for table in TABLES:
        src = (csv_dir / f"{table}.csv").as_posix()
        con.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv_auto('{src}', header = true, sample_size = -1)")
        print(f"{table:<16} {con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:>12,} rows")

    for table in TABLES:
        if table == "sales":
            for month in range(1, 13):
                path = OUT / "sales" / f"month={month:02d}"
                path.mkdir(parents=True, exist_ok=True)
                con.execute(f"""COPY (SELECT * FROM sales WHERE month(SalesDate) = {month}
                                      ORDER BY SalesDate, Store, Brand)
                                TO '{(path / 'data.parquet').as_posix()}' (FORMAT parquet, COMPRESSION zstd)""")
        else:
            con.execute(f"COPY {table} TO '{(OUT / f'{table}.parquet').as_posix()}' (FORMAT parquet, COMPRESSION zstd)")
    print(f"Written to {OUT}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
