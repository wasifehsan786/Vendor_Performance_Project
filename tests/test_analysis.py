"""The research-question functions and the data checks."""

import pandas as pd
import pytest

from vendor_analysis import analysis as A
from vendor_analysis import validate


def test_headline(vbs):
    h = A.headline(vbs)
    assert h["sales"] == 180
    assert h["cogs"] == 152
    assert h["gross_profit"] == 28
    assert h["loss_making_products"] == 1
    assert h["products_never_sold"] == 1
    assert h["freight"] == pytest.approx(11)


def test_brand_performance_only_counts_brands_that_sold(vbs):
    bp = A.brand_performance(vbs)
    assert set(bp["description"]) == {"Ten", "Eleven"}


def test_promotion_candidates_are_low_sales_and_high_margin():
    vbs = pd.DataFrame({
        "brand": range(10), "description": [f"B{i}" for i in range(10)], "vendor_name": "V",
        "sales_dollars": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
        "gross_profit": [9, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "sales_qty": 1,
    })
    cand, sales_cut, margin_cut = A.promotion_candidates(vbs, low_q=0.2, high_q=0.8)
    assert list(cand["description"]) == ["B0"]    # lowest sales and a 90% margin


def test_concentration():
    vs = pd.DataFrame({"vendor_name": ["A", "B", "C"], "purchase_dollars": [50, 30, 20],
                       "sales_dollars": [60, 30, 10]})
    c = A.concentration(vs, n=2)
    assert c["top_n_purchase_share"] == pytest.approx(0.8)
    assert c["hhi"] == pytest.approx(10_000 * (0.25 + 0.09 + 0.04))
    assert c["largest_vendor"] == "A"
    assert c["vendors_for_80pct"] == 2


def test_bulk_purchasing_separates_product_mix_from_discounts():
    # Cheap product bought in large orders, expensive product in small ones, prices never change
    lines = pd.DataFrame({"Brand": [1, 1, 1, 2, 2, 2],
                          "PurchasePrice": [2, 2, 2, 30, 30, 30],
                          "Quantity": [100, 120, 90, 1, 2, 3]})
    b = A.bulk_purchasing(lines)
    assert b["brands_with_price_changes"] == 0     # no volume discount exists...
    assert b["naive_reduction"] > 0.5              # ...yet the naive comparison suggests a big one


def test_vendor_turnover_filters_small_vendors(vs):
    t = A.vendor_turnover(vs, min_sales=0)
    assert t["vendor_name"].tolist() == ["V2", "V1"]          # V2 holds stock but sold nothing: turnover 0
    assert t.set_index("vendor_name").loc["V1", "inventory_turnover"] == pytest.approx(152 / 36)          # (72 + 80) / average stock of brand 10
    assert A.vendor_turnover(vs, min_sales=1_000).empty


def test_slow_moving_stock(vbs):
    p = A.slow_moving_stock(vbs, days=180).set_index("brand")
    # brand 10: 10 units left, 12 sold in the year -> about 305 days of stock -> slow
    assert p.loc[10, "days_of_stock"] == pytest.approx(10 / (12 / 366))
    assert p.loc[10, "slow_moving"]
    assert p.loc[20, "slow_moving"]               # never sold at all


def test_confidence_interval_contains_mean():
    mean, lo, hi = A.confidence_interval(pd.Series([1.0, 2.0, 3.0, 4.0]))
    assert lo < mean == 2.5 < hi


def test_validation_passes_on_consistent_data(con, expected_rows):
    report = validate.run(con, expected_rows)
    assert report.ok, str(report)


def test_validation_catches_wrong_row_counts(con, expected_rows):
    wrong = dict(expected_rows, sales=999)
    assert not validate.run(con, wrong).ok


def test_dollar_checks_tolerate_float_rounding_on_large_totals():
    assert validate.close(452_062_952.02, 452_062_952.05)      # 3 cents in $452M: rounding
    assert not validate.close(452_062_952.02, 452_062_960.00)  # $8: a real difference
    assert not validate.close(100.00, 100.02)
