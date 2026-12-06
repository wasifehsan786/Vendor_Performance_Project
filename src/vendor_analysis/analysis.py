"""The research questions, as functions of the summary tables (pandas DataFrames).

Each function takes vendor_brand_summary (vbs) and/or vendor_summary (vs) and returns plain
tables or numbers, so the notebooks, tests and dashboard all use the same calculations.
"""

import numpy as np
import pandas as pd
from scipy import stats

from . import config


# ---------------------------------------------------------------------------------- headline
def headline(vbs: pd.DataFrame) -> dict:
    """Company-wide totals for 2024."""
    sales = vbs["sales_dollars"].sum()
    cogs = vbs["cogs"].sum()
    gp = vbs["gross_profit"].sum()
    freight = vbs["freight_allocated"].sum()
    avg_inv = vbs["avg_inventory_cost"].sum()
    return {
        "sales": sales,
        "purchases": vbs["purchase_dollars"].sum(),
        "cogs": cogs,
        "gross_profit": gp,
        "gross_margin": gp / sales,
        "freight": freight,
        "profit_after_freight": gp - freight,
        "excise_tax": vbs["excise_tax"].sum(),
        "begin_inventory_cost": vbs["begin_inventory_cost"].sum(),
        "end_inventory_cost": vbs["end_inventory_cost"].sum(),
        "inventory_turnover": cogs / avg_inv,
        "days_of_inventory": config.DAYS_IN_PERIOD * avg_inv / cogs,
        "vendors": vbs.loc[vbs["sales_qty"] > 0, "vendor_number"].nunique(),
        "brands": vbs.loc[vbs["sales_qty"] > 0, "brand"].nunique(),
        "loss_making_products": int((vbs["gross_profit"] < 0).sum()),
        "loss_making_amount": vbs.loc[vbs["gross_profit"] < 0, "gross_profit"].sum(),
        "products_never_sold": int(((vbs["sales_qty"] == 0) & (vbs["purchase_qty"] > 0)).sum()),
    }


# ---------------------------------------------------------------------------------- RQ1
def brand_performance(vbs: pd.DataFrame) -> pd.DataFrame:
    """One row per brand (product name, all bottle sizes together) that sold something."""
    sold = vbs[vbs["sales_dollars"] > 0]
    g = sold.groupby("description", as_index=False).agg(
        vendor_name=("vendor_name", lambda s: s.mode().iat[0]),
        products=("brand", "nunique"),
        sales_dollars=("sales_dollars", "sum"),
        gross_profit=("gross_profit", "sum"),
        sales_qty=("sales_qty", "sum"),
    )
    g["gross_margin"] = g["gross_profit"] / g["sales_dollars"]
    return g


def promotion_candidates(vbs: pd.DataFrame,
                         low_q: float = config.LOW_SALES_QUANTILE,
                         high_q: float = config.HIGH_MARGIN_QUANTILE) -> tuple[pd.DataFrame, float, float]:
    """RQ1: brands in the bottom low_q of sales but the top high_q of margin.

    Returns (candidates, sales threshold, margin threshold).
    """
    bp = brand_performance(vbs)
    sales_cut = bp["sales_dollars"].quantile(low_q)
    margin_cut = bp["gross_margin"].quantile(high_q)
    cand = bp[(bp["sales_dollars"] < sales_cut) & (bp["gross_margin"] > margin_cut)]
    return cand.sort_values("gross_margin", ascending=False), sales_cut, margin_cut


# ---------------------------------------------------------------------------------- RQ2
def top_vendors(vs: pd.DataFrame, n: int = 10, by: str = "sales_dollars") -> pd.DataFrame:
    return vs.nlargest(n, by)[["vendor_name", "sales_dollars", "gross_profit", "gross_margin",
                               "sales_share", "inventory_turnover"]]


def top_brands(vbs: pd.DataFrame, n: int = 10, by: str = "sales_dollars") -> pd.DataFrame:
    return brand_performance(vbs).nlargest(n, by)


# ---------------------------------------------------------------------------------- RQ3
def concentration(vs: pd.DataFrame, n: int = 10) -> dict:
    """RQ3: how much of purchases (and sales) the n largest vendors account for, plus the HHI."""
    p = vs.sort_values("purchase_dollars", ascending=False)
    share = p["purchase_dollars"] / p["purchase_dollars"].sum()
    s = vs["sales_dollars"] / vs["sales_dollars"].sum()
    return {
        "top_n_purchase_share": share.head(n).sum(),
        "top_n_sales_share": s.sort_values(ascending=False).head(n).sum(),
        "largest_vendor": p["vendor_name"].iloc[0],
        "largest_vendor_share": share.iloc[0],
        "hhi": 10_000 * (share ** 2).sum(),
        "vendors_for_80pct": int((share.cumsum() < 0.80).sum() + 1),
        "vendor_count": int((vs["purchase_dollars"] > 0).sum()),
    }


# ---------------------------------------------------------------------------------- RQ4
def bulk_purchasing(purchase_lines: pd.DataFrame) -> dict:
    """RQ4: does buying more per order lower the unit price?

    purchase_lines needs Brand, PurchasePrice and Quantity (one row per purchase line).
    Compares the naive view (across all products) with the like-for-like view (within a brand).
    """
    df = purchase_lines[["Brand", "PurchasePrice", "Quantity"]]
    prices_per_brand = df.groupby("Brand")["PurchasePrice"].nunique()
    terciles = pd.qcut(df["Quantity"].rank(method="first"), 3, labels=["Small", "Medium", "Large"])
    naive = df.groupby(terciles, observed=True)["PurchasePrice"].mean()
    return {
        "brands": int(prices_per_brand.size),
        "brands_with_price_changes": int((prices_per_brand > 1).sum()),
        "naive_unit_price_by_order_size": naive,
        "naive_reduction": 1 - naive["Large"] / naive["Small"],
    }


# ---------------------------------------------------------------------------------- RQ5
def vendor_turnover(vs: pd.DataFrame, min_sales: float = config.MIN_VENDOR_SALES) -> pd.DataFrame:
    """RQ5: inventory turnover (cost of goods sold / average stock at cost) by vendor."""
    v = vs[(vs["sales_dollars"] >= min_sales) & (vs["avg_inventory_cost"] > 0)].copy()
    v["days_of_inventory"] = config.DAYS_IN_PERIOD / v["inventory_turnover"]
    return v.sort_values("inventory_turnover")[
        ["vendor_name", "sales_dollars", "avg_inventory_cost", "inventory_turnover", "days_of_inventory"]]


# ---------------------------------------------------------------------------------- RQ6
def slow_moving_stock(vbs: pd.DataFrame, days: int = config.SLOW_MOVING_DAYS) -> pd.DataFrame:
    """RQ6: year-end stock at cost, and the part that would take more than `days` to sell.

    Days of stock = closing units / units sold per day in 2024. Products that sold nothing are slow-moving.
    """
    p = vbs[vbs["end_units"] > 0].copy()
    per_day = p["sales_qty"] / config.DAYS_IN_PERIOD
    p["days_of_stock"] = np.where(per_day > 0, p["end_units"] / per_day.where(per_day > 0, 1), np.inf)
    p["slow_moving"] = p["days_of_stock"] > days
    return p


def slow_moving_by_vendor(vbs: pd.DataFrame, days: int = config.SLOW_MOVING_DAYS) -> pd.DataFrame:
    p = slow_moving_stock(vbs, days)
    g = p.groupby("vendor_name").agg(
        year_end_stock=("end_inventory_cost", "sum"),
        slow_moving_stock=("end_inventory_cost", lambda s: s[p.loc[s.index, "slow_moving"]].sum()),
    )
    g["slow_share"] = g["slow_moving_stock"] / g["year_end_stock"]
    return g.sort_values("slow_moving_stock", ascending=False)


# ---------------------------------------------------------------------------------- RQ7 / RQ8
def confidence_interval(values: pd.Series, confidence: float = 0.95) -> tuple[float, float, float]:
    """Mean and t-based confidence interval of the mean."""
    values = pd.Series(values).dropna()
    mean = values.mean()
    half = stats.t.ppf((1 + confidence) / 2, len(values) - 1) * stats.sem(values)
    return mean, mean - half, mean + half


def margin_by_vendor_size(vs: pd.DataFrame, min_sales: float = config.MIN_VENDOR_SALES) -> dict:
    """RQ7/RQ8: do the largest vendors (top quartile by sales) earn different margins from the smallest?

    Compares vendor-level gross margins with 95% confidence intervals and Welch's t-test
    (which does not assume equal variances).
    """
    v = vs[vs["sales_dollars"] >= min_sales]
    q1, q3 = v["sales_dollars"].quantile([0.25, 0.75])
    large = v.loc[v["sales_dollars"] >= q3, "gross_margin"]
    small = v.loc[v["sales_dollars"] <= q1, "gross_margin"]
    t, p = stats.ttest_ind(large, small, equal_var=False)
    return {
        "large": large, "small": small,
        "large_ci": confidence_interval(large), "small_ci": confidence_interval(small),
        "t_stat": t, "p_value": p,
        "large_weighted_margin": vs.loc[large.index, "gross_profit"].sum() / vs.loc[large.index, "sales_dollars"].sum(),
        "small_weighted_margin": vs.loc[small.index, "gross_profit"].sum() / vs.loc[small.index, "sales_dollars"].sum(),
    }


# ---------------------------------------------------------------------------------- freight
def freight_by_vendor(vs: pd.DataFrame, min_purchases: float = 100_000) -> pd.DataFrame:
    """Freight as a share of purchase value, for vendors with meaningful purchases."""
    v = vs[vs["purchase_dollars"] >= min_purchases]
    return v.sort_values("freight_rate", ascending=False)[
        ["vendor_name", "purchase_dollars", "freight", "freight_rate"]]
