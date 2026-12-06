import plotly.graph_objects as go
import streamlit as st
from common import A, NEUTRAL, ORANGE, TEXT, config, footer, kpis, load, money, style

d = load()
vbs, vs = d["vendor_brand_summary"], d["vendor_summary"]
h = A.headline(vbs)

st.title("Inventory and cash")
st.caption("How much cash is tied up in stock that sells slowly, and which vendors' stock turns over least.")

days = st.select_slider("Count stock as slow-moving if it would take more than … days to sell",
                        options=[90, 120, 180, 270, 365], value=config.SLOW_MOVING_DAYS)
s = A.slow_moving_stock(vbs, days)
slow_total = s.loc[s["slow_moving"], "end_inventory_cost"].sum()
never = s.loc[s["sales_qty"] == 0, "end_inventory_cost"].sum()

kpis([
    ("Year-end stock (at cost)", money(h["end_inventory_cost"]), None),
    ("Slow-moving stock", money(slow_total), "Stock that would take longer than the chosen number of days to sell",
     f"{slow_total / h['end_inventory_cost']:.0%} of year-end stock", None, "off"),
    ("Cash released by clearing half", money(slow_total / 2), None),
    ("Stock that never sold", money(never), "Products with stock on 31 Dec and no sales all year"),
])

sv = A.slow_moving_by_vendor(vbs, days).head(12).iloc[::-1]
fig = go.Figure()
fig.add_trace(go.Bar(y=sv.index, x=sv["year_end_stock"] - sv["slow_moving_stock"], orientation="h",
                     name="Other stock", marker_color=NEUTRAL, hovertemplate="%{y}<br>$%{x:,.0f}<extra></extra>"))
fig.add_trace(go.Bar(y=sv.index, x=sv["slow_moving_stock"], orientation="h", name=f"Slow-moving (> {days} days)",
                     marker_color=ORANGE, text=[f"{money(x)} ({p:.0%})" for x, p in zip(sv["slow_moving_stock"], sv["slow_share"])],
                     textposition="outside", textfont={"color": TEXT}, hovertemplate="%{y}<br>$%{x:,.0f}<extra></extra>"))
fig.update_layout(barmode="stack")
fig.update_xaxes(tickprefix="$", tickformat="~s", range=[0, sv["year_end_stock"].max() * 1.3])
st.plotly_chart(style(fig, "Vendors with the most slow-moving stock", "Year-end stock at cost", height=470),
                use_container_width=True)

t = A.vendor_turnover(vs)
slow = t.head(12).iloc[::-1]
typical = config.DAYS_IN_PERIOD / t["inventory_turnover"].median()
fig = go.Figure(go.Bar(
    y=slow["vendor_name"], x=slow["days_of_inventory"], orientation="h", marker_color=ORANGE,
    text=[f"{d_:.0f} days" for d_ in slow["days_of_inventory"]], textposition="outside", textfont={"color": TEXT},
    hovertemplate="%{y}<br>%{x:.0f} days of stock<extra></extra>"))
fig.add_vline(x=typical, line_dash="dash", line_color="#9c9c9c")
fig.update_xaxes(title="Days of stock on hand at the 2024 sales rate", range=[0, slow["days_of_inventory"].max() * 1.2])
st.plotly_chart(style(fig, "Slowest-selling vendors", f"Lowest inventory turnover among vendors with at least $10K of sales. Dashed line: typical vendor ({typical:.0f} days)",
                      height=470), use_container_width=True)
footer()
