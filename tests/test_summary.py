"""The summary SQL, checked against numbers worked out by hand from the toy data in conftest.py."""

import pytest

from vendor_analysis import db


def row(vbs, brand):
    return vbs.set_index("brand").loc[brand]


def test_one_row_per_vendor_and_brand(vbs):
    assert len(vbs) == 3
    assert not vbs.duplicated(["vendor_number", "brand"]).any()


def test_cost_of_goods_sold_uses_units_sold_not_units_bought(vbs):
    b = row(vbs, 10)
    assert b["purchase_dollars"] == 120          # 20 units bought at $6
    assert b["cogs"] == 72                       # but only 12 sold: 12 x $6
    assert b["gross_profit"] == 48               # $120 sales - $72
    assert b["gross_margin"] == pytest.approx(0.4)


def test_products_sold_below_cost_keep_their_loss(vbs):
    b = row(vbs, 11)
    assert b["gross_profit"] == -20              # 4 sold for $60, cost 4 x $20 = $80
    assert b["gross_margin"] < 0


def test_products_never_sold_have_zero_sales_not_missing(vbs):
    b = row(vbs, 20)
    assert b["sales_qty"] == 0 and b["sales_dollars"] == 0 and b["cogs"] == 0


def test_freight_is_split_by_purchase_value_not_repeated(vbs):
    assert row(vbs, 10)["freight_allocated"] == pytest.approx(6)   # V1 freight $10 x 120/200
    assert row(vbs, 11)["freight_allocated"] == pytest.approx(4)   # $10 x 80/200
    assert vbs["freight_allocated"].sum() == pytest.approx(11)     # every freight dollar exactly once


def test_inventory_is_valued_at_cost(vbs):
    b = row(vbs, 10)
    assert b["begin_inventory_cost"] == 12       # 2 units x $6
    assert b["end_inventory_cost"] == 60         # 10 units x $6
    assert b["inventory_turnover"] == pytest.approx(72 / 36)   # COGS / average stock at cost
    assert row(vbs, 20)["end_inventory_cost"] == 100           # 50 unsold units x $2, not the $4 shelf price


def test_sell_through(vbs):
    assert row(vbs, 10)["sell_through"] == pytest.approx(12 / 22)


def test_vendor_names_are_trimmed(vbs):
    assert set(vbs["vendor_name"]) == {"V1", "V2"}


def test_vendor_summary_adds_up(vs, vbs):
    v1 = vs.set_index("vendor_number").loc[1]
    assert v1["sales_dollars"] == 180
    assert v1["gross_profit"] == 28
    assert v1["gross_margin"] == pytest.approx(28 / 180)
    assert vs["sales_dollars"].sum() == vbs["sales_dollars"].sum()
    assert vs["purchase_share"].sum() == pytest.approx(1)


def test_every_query_runs(con):
    for name in db.list_queries():
        if name.startswith(("02_", "03_")):
            continue                              # these build tables, already run by the fixture
        db.run_query(name, con)


def test_inventory_reconciles(con):
    assert db.run_query("04_inventory_reconciliation.sql", con)["difference"].iat[0] == 0
