"""The headline figures quoted in the README and dashboards, checked against the real processed data."""

from pathlib import Path

import pandas as pd
import pytest

PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "vendor_brand_summary.parquet"

pytestmark = pytest.mark.skipif(not PATH.exists(), reason="processed data not built")


@pytest.fixture(scope="module")
def b():
    return pd.read_parquet(PATH)


def test_sales_profit_and_margin(b):
    sales, cogs = b.sales_dollars.sum(), b.cogs.sum()
    assert sales == pytest.approx(452_062_952, abs=1)
    assert sales - cogs == pytest.approx(138_677_652, abs=1)
    assert (sales - cogs) / sales == pytest.approx(0.3068, abs=1e-4)


def test_purchases_and_freight(b):
    assert b.purchase_dollars.sum() == pytest.approx(321_900_766, abs=1)
    assert b.freight_allocated.sum() == pytest.approx(1_640_475, abs=1)


def test_inventory(b):
    assert b.end_inventory_cost.sum() == pytest.approx(55_296_617, abs=1)
    turnover = b.cogs.sum() / b.avg_inventory_cost.sum()
    assert turnover == pytest.approx(6.13, abs=0.01)
    days = b.end_units / (b.sales_qty / 366)
    slow = b[(b.end_units > 0) & ((b.sales_qty == 0) | (days > 180))].end_inventory_cost.sum()
    assert slow == pytest.approx(10_693_266, abs=1)


def test_below_cost_products(b):
    loss = b[(b.sales_qty > 0) & (b.gross_profit < 0)]
    assert len(loss) == 107
    assert -loss.gross_profit.sum() == pytest.approx(269_748, abs=1)


def test_supplier_concentration(b):
    p = b.groupby("vendor_number").purchase_dollars.sum().sort_values(ascending=False)
    share = p / p.sum()
    assert share.head(10).sum() == pytest.approx(0.653, abs=0.001)
    assert share.iloc[0] == pytest.approx(0.158, abs=0.001)
    assert (share * 100).pow(2).sum() == pytest.approx(601, abs=1)
    assert p.head(10).sum() * 0.02 == pytest.approx(4_200_000, rel=0.02)
