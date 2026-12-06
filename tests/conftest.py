"""A tiny, hand-checkable version of the six raw tables, built in an in-memory DuckDB.

Two vendors:
  V1 (vendor 1): brand 10 (cost 6, 3 purchase lines), brand 11 (cost 20, sold below cost)
  V2 (vendor 2): brand 20 (cost 2, never sold)
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vendor_analysis import db  # noqa: E402


def _tables() -> dict[str, pd.DataFrame]:
    purchases = pd.DataFrame({
        "InventoryId": ["a", "a", "b", "c", "d"],
        "Store": [1, 1, 1, 1, 1],
        "Brand": [10, 10, 10, 11, 20],
        "Description": ["Ten", "Ten", "Ten", "Eleven", "Twenty"],
        "Size": ["750mL"] * 5,
        "VendorNumber": [1, 1, 1, 1, 2],
        "VendorName": ["V1 ", "V1 ", "V1 ", "V1 ", "V2"],
        "PONumber": [100, 100, 101, 102, 200],
        "PODate": pd.to_datetime(["2023-12-28", "2023-12-28", "2024-03-01", "2024-03-01", "2024-05-01"]),
        "ReceivingDate": pd.to_datetime(["2024-01-02", "2024-01-02", "2024-03-05", "2024-03-05", "2024-05-05"]),
        "InvoiceDate": pd.to_datetime(["2024-01-03"] * 2 + ["2024-03-06"] * 2 + ["2024-05-06"]),
        "PayDate": pd.to_datetime(["2024-02-01"] * 5),
        "PurchasePrice": [6.0, 6.0, 6.0, 20.0, 2.0],
        "Quantity": [10, 5, 5, 4, 50],
        "Dollars": [60.0, 30.0, 30.0, 80.0, 100.0],
        "Classification": [1] * 5,
    })
    sales = pd.DataFrame({
        "InventoryId": ["a", "a", "c"],
        "Store": [1, 1, 1],
        "Brand": [10, 10, 11],
        "Description": ["Ten", "Ten", "Eleven"],
        "Size": ["750mL"] * 3,
        "SalesQuantity": [8, 4, 4],
        "SalesDollars": [80.0, 40.0, 60.0],
        "SalesPrice": [10.0, 10.0, 15.0],
        "SalesDate": pd.to_datetime(["2024-01-10", "2024-06-10", "2024-07-01"]),
        "Volume": [750.0] * 3,
        "Classification": [1] * 3,
        "ExciseTax": [1.0, 0.5, 0.5],
        "VendorNo": [1, 1, 1],
        "VendorName": ["V1 ", "V1 ", "V1 "],
    })
    purchase_prices = pd.DataFrame({
        "Brand": [10, 11, 20],
        "Description": ["Ten", "Eleven", "Twenty"],
        "Price": [10.0, 25.0, 4.0],
        "Size": ["750mL"] * 3,
        "Volume": ["750"] * 3,
        "Classification": [1] * 3,
        "PurchasePrice": [6.0, 20.0, 2.0],
        "VendorNumber": [1, 1, 2],
        "VendorName": ["V1", "V1", "V2"],
    })
    vendor_invoice = pd.DataFrame({
        "VendorNumber": [1, 1, 2],
        "VendorName": ["V1", "V1", "V2"],
        "InvoiceDate": pd.to_datetime(["2024-01-03", "2024-03-06", "2024-05-06"]),
        "PONumber": [100, 101, 200],
        "PODate": pd.to_datetime(["2023-12-28", "2024-03-01", "2024-05-01"]),
        "PayDate": pd.to_datetime(["2024-02-01"] * 3),
        "Quantity": [15, 9, 50],
        "Dollars": [90.0, 110.0, 100.0],
        "Freight": [4.0, 6.0, 1.0],
        "Approval": [None, None, None],
    })
    # opening + bought - sold = closing:  brand 10: 2 + 20 - 12 = 10;  brand 11: 0 + 4 - 4 = 0;  brand 20: 0 + 50 - 0 = 50
    begin_inventory = pd.DataFrame({
        "InventoryId": ["a"], "Store": [1], "City": ["X"], "Brand": [10], "Description": ["Ten"],
        "Size": ["750mL"], "onHand": [2], "Price": [10.0], "startDate": pd.to_datetime(["2024-01-01"]),
    })
    end_inventory = pd.DataFrame({
        "InventoryId": ["a", "d"], "Store": [1, 1], "City": ["X", "X"], "Brand": [10, 20],
        "Description": ["Ten", "Twenty"], "Size": ["750mL"] * 2, "onHand": [10, 50], "Price": [10.0, 4.0],
        "endDate": pd.to_datetime(["2024-12-31"] * 2),
    })
    return dict(purchases=purchases, sales=sales, purchase_prices=purchase_prices,
                vendor_invoice=vendor_invoice, begin_inventory=begin_inventory, end_inventory=end_inventory)


@pytest.fixture(scope="session")
def raw_dir(tmp_path_factory) -> Path:
    """The toy tables written in the same layout as data/raw."""
    d = tmp_path_factory.mktemp("raw")
    for name, df in _tables().items():
        if name == "sales":
            for month, part in df.groupby(df["SalesDate"].dt.month):
                p = d / "sales" / f"month={month:02d}"
                p.mkdir(parents=True)
                part.to_parquet(p / "data.parquet", index=False)
        else:
            df.to_parquet(d / f"{name}.parquet", index=False)
    return d


@pytest.fixture(scope="session")
def con(raw_dir):
    c = db.connect(":memory:")
    db.load_raw(c, raw_dir)
    db.build_summaries(c)
    yield c
    c.close()


@pytest.fixture(scope="session")
def vbs(con) -> pd.DataFrame:
    return con.execute("SELECT * FROM vendor_brand_summary").df()


@pytest.fixture(scope="session")
def vs(con) -> pd.DataFrame:
    return con.execute("SELECT * FROM vendor_summary").df()


@pytest.fixture(scope="session")
def expected_rows() -> dict:
    return {k: len(v) for k, v in _tables().items()}
