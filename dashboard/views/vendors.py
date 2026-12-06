import plotly.graph_objects as go
import streamlit as st
from common import A, AQUA, BLUE, MONTHS, NEUTRAL, ORANGE, TEXT, config, footer, kpis, load, money, style

d = load()
vbs, vs, mvs = d["vendor_brand_summary"], d["vendor_summary"], d["monthly_vendor_sales"]

st.title("Vendor explorer")
st.caption("Pick a vendor to see its sales, profit, stock and best and worst products, compared with the typical vendor.")

ranked = vs[vs["sales_dollars"] > 0].sort_values("sales_dollars", ascending=False)
name = st.selectbox("Vendor (largest first)", ranked["vendor_name"], index=0)
v = ranked.set_index("vendor_name").loc[name]
products = vbs[vbs["vendor_number"] == v["vendor_number"]]
rank = ranked["vendor_name"].tolist().index(name) + 1
median_margin = ranked.loc[ranked["sales_dollars"] >= config.MIN_VENDOR_SALES, "gross_margin"].median()
median_turn = ranked.loc[ranked["sales_dollars"] >= config.MIN_VENDOR_SALES, "inventory_turnover"].median()

spark = mvs[mvs["vendor_number"] == v["vendor_number"]].set_index("month").reindex(range(1, 13), fill_value=0)["sales_dollars"]
turn = v["inventory_turnover"]
kpis([
    ("Sales", money(v["sales_dollars"]), f"Rank {rank} of {len(ranked)}; {v['sales_share']:.1%} of all sales. Sparkline: sales by month.",
     f"{v['sales_share']:.1%} of all sales", spark, "off"),
    ("Gross margin", f"{v['gross_margin']:.1%}", f"Typical vendor: {median_margin:.1%}",
     f"{(v['gross_margin'] - median_margin) * 100:+.1f} pts vs typical vendor"),
    ("Gross profit", money(v["gross_profit"]), None),
    ("Inventory turnover", f"{turn:.1f}×" if turn == turn else "n/a", f"Typical vendor: {median_turn:.1f}×",
     f"{turn - median_turn:+.1f}× vs typical vendor" if turn == turn else None),
    ("Year-end stock (at cost)", money(v["end_inventory_cost"]), None),
])

left, right = st.columns(2)
with left:
    m = mvs[mvs["vendor_number"] == v["vendor_number"]].set_index("month").reindex(range(1, 13), fill_value=0)
    fig = go.Figure(go.Bar(x=MONTHS, y=m["sales_dollars"], marker_color=BLUE,
                           hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    st.plotly_chart(style(fig, "Sales by month"), use_container_width=True)

with right:
    top = products.nlargest(10, "gross_profit").iloc[::-1]
    labels = top["description"] + " (" + top["size"].fillna("") + ")"
    fig = go.Figure(go.Bar(
        x=top["gross_profit"], y=labels, orientation="h", marker_color=AQUA,
        text=[f"{money(g)} · {m:.0%}" for g, m in zip(top["gross_profit"], top["gross_margin"])],
        textposition="outside", textfont={"color": TEXT},
        hovertemplate="%{y}<br>Gross profit $%{x:,.0f}<extra></extra>"))
    fig.update_xaxes(tickprefix="$", tickformat="~s", range=[min(0, top["gross_profit"].min()), top["gross_profit"].max() * 1.4])
    st.plotly_chart(style(fig, "Most profitable products", "Label: gross profit · margin"), use_container_width=True)

st.subheader("Where this vendor stands")
others = ranked[ranked["sales_dollars"] >= config.MIN_VENDOR_SALES]
fig = go.Figure()
fig.add_trace(go.Scatter(
    x=others["sales_dollars"], y=others["gross_margin"], mode="markers", name="Other vendors",
    marker={"color": NEUTRAL, "size": 8, "opacity": 0.6}, text=others["vendor_name"],
    hovertemplate="%{text}<br>Sales $%{x:,.0f}<br>Margin %{y:.1%}<extra></extra>"))
fig.add_trace(go.Scatter(
    x=[v["sales_dollars"]], y=[v["gross_margin"]], mode="markers", name=name,
    marker={"color": ORANGE, "size": 14, "line": {"color": "#191919", "width": 2}},
    hovertemplate=f"{name}<br>Sales $%{{x:,.0f}}<br>Margin %{{y:.1%}}<extra></extra>"))
fig.update_xaxes(type="log", tickprefix="$", tickformat="~s", title="Sales (log scale)")
fig.update_yaxes(tickformat=".0%", title="Gross margin")
st.plotly_chart(style(fig, "Sales and margin, all vendors with at least $10K of sales", height=380), use_container_width=True)

with st.expander(f"All {len(products):,} products from {name}"):
    st.dataframe(
        products[["description", "size", "unit_cost", "retail_price", "sales_qty", "sales_dollars",
                  "gross_profit", "gross_margin", "end_units", "end_inventory_cost"]]
        .sort_values("sales_dollars", ascending=False),
        hide_index=True, use_container_width=True,
        column_config={
            "description": "Product", "size": "Size",
            "unit_cost": st.column_config.NumberColumn("Unit cost", format="$%.2f"),
            "retail_price": st.column_config.NumberColumn("Shelf price", format="$%.2f"),
            "sales_qty": st.column_config.NumberColumn("Units sold", format="%d"),
            "sales_dollars": st.column_config.NumberColumn("Sales", format="$%.0f"),
            "gross_profit": st.column_config.NumberColumn("Gross profit", format="$%.0f"),
            "gross_margin": st.column_config.NumberColumn("Margin", format="percent"),
            "end_units": st.column_config.NumberColumn("Units in stock 31 Dec", format="%d"),
            "end_inventory_cost": st.column_config.NumberColumn("Stock at cost", format="$%.0f"),
        })
footer()
