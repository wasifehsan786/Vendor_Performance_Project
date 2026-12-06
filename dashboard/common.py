"""Shared data loading, colours and chart styling for the dashboard pages."""

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vendor_analysis import analysis as A  # noqa: E402
from vendor_analysis import config, db  # noqa: E402

SURFACE = "#191919"
SERIES = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]
BLUE, ORANGE, AQUA, YELLOW = SERIES[:4]
TEXT, TEXT_2, GRID, NEUTRAL, NEGATIVE = "#efefef", "#9c9c9c", "#303030", "#6b6b6b", "#eb6263"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


@st.cache_data
def load() -> dict[str, pd.DataFrame]:
    tables = {name: db.load_processed(name) for name in
              ("vendor_brand_summary", "vendor_summary", "monthly_sales", "monthly_vendor_sales")}
    vbs = tables["vendor_brand_summary"]
    tables["vendor_brand_summary"] = vbs.assign(vendor_name=vbs["vendor_name"].str.title())
    tables["vendor_summary"] = tables["vendor_summary"].assign(
        vendor_name=tables["vendor_summary"]["vendor_name"].str.title())
    return tables


def money(value: float, decimals: int = 1) -> str:
    a = abs(value)
    sign = "-" if value < 0 else ""
    for div, unit in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if a >= div:
            return f"{sign}${a / div:.{decimals}f}{unit}"
    return f"{sign}${a:,.0f}"


def style(fig: go.Figure, title: str = "", subtitle: str = "", height: int = 420) -> go.Figure:
    text = f"<b>{title}</b>" + (f"<br><span style='font-size:12px;color:{TEXT_2}'>{subtitle}</span>" if subtitle else "")
    fig.update_layout(
        title={"text": text, "x": 0, "xanchor": "left", "font": {"size": 16, "color": TEXT}},
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE, height=height,
        font={"color": TEXT_2, "size": 12},
        margin={"l": 10, "r": 20, "t": 70 if subtitle else 50, "b": 10},
        hoverlabel={"bgcolor": "#262626", "bordercolor": GRID, "font": {"color": TEXT}},
        legend={"orientation": "h", "y": -0.15, "font": {"color": TEXT_2}},
    )
    fig.update_traces(cliponaxis=False, selector={"type": "bar"})
    fig.update_xaxes(gridcolor=GRID, linecolor="#474747", zeroline=False)
    fig.update_yaxes(gridcolor=GRID, linecolor="#474747", zeroline=False)
    return fig


def kpis(items: list[tuple]) -> None:
    """A row of metric tiles: (label, value, help text[, delta[, sparkline values[, delta colour]]]).

    The delta compares the value with a benchmark (typical vendor, 1 January, first half of the year);
    the sparkline shows the monthly trend where there is one.
    """
    for col, item in zip(st.columns(len(items)), items):
        label, value, help_, *extra = item
        delta, spark, colour = (extra + [None, None, None])[:3]
        kwargs = {}
        if delta:
            kwargs.update(delta=delta, delta_color=colour or "normal")
        if spark is not None:
            kwargs.update(chart_data=list(spark), chart_type="line")
        col.metric(label, value, help=help_, **kwargs)


def footer() -> None:
    st.caption("Data: one year (2024) of purchases, sales, inventory and vendor invoices for an 80-store drinks "
               "retailer, 15.6 million rows. Profit is gross profit (sales − cost of goods sold); stock is valued at cost.")
