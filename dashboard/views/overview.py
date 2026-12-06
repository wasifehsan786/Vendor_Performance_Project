import plotly.graph_objects as go
import streamlit as st
from common import A, BLUE, MONTHS, ORANGE, TEXT, footer, kpis, load, money, style

d = load()
vbs, vs, monthly = d["vendor_brand_summary"], d["vendor_summary"], d["monthly_sales"]
h = A.headline(vbs)
c = A.concentration(vs)

st.title("Overview")
st.caption("The business in 2024: what it sold, what it earned and how much stock it holds.")

m_sales = monthly.sort_values("month")["sales_dollars"]
h2_vs_h1 = m_sales.iloc[6:].sum() / m_sales.iloc[:6].sum() - 1
kpis([
    ("Sales", money(h["sales"]), "Revenue from 12.8 million sales lines. Sparkline: sales by month. H2 vs H1 compares July-December with January-June.",
     f"{h2_vs_h1:+.1%} H2 vs H1", m_sales, "normal"),
    ("Gross profit", money(h["gross_profit"]), "Sales minus the cost of the units sold"),
    ("Gross margin", f"{h['gross_margin']:.1%}", "Gross profit as a share of sales"),
    ("Year-end stock (at cost)", money(h["end_inventory_cost"]), "More stock than a year earlier means more cash tied up.",
     f"{money(h['end_inventory_cost'] - h['begin_inventory_cost'])} vs 1 January", None, "inverse"),
    ("Inventory turnover", f"{h['inventory_turnover']:.1f}×",
     f"Stock sells through {h['inventory_turnover']:.1f} times a year, about {h['days_of_inventory']:.0f} days on the shelf"),
])

left, right = st.columns([1.3, 1])
with left:
    fig = go.Figure(go.Bar(x=MONTHS, y=monthly["sales_dollars"], marker_color=BLUE,
                           hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    st.plotly_chart(style(fig, "Sales by month", "Peaks in July and December"), use_container_width=True)

with right:
    top = vs.nlargest(10, "sales_dollars").iloc[::-1]
    fig = go.Figure(go.Bar(
        x=top["sales_dollars"], y=top["vendor_name"], orientation="h", marker_color=BLUE,
        text=[f"{money(s)} · {m:.0%}" for s, m in zip(top["sales_dollars"], top["gross_margin"])],
        textposition="outside", textfont={"color": TEXT},
        hovertemplate="%{y}<br>Sales $%{x:,.0f}<extra></extra>"))
    fig.update_xaxes(tickprefix="$", tickformat="~s", range=[0, top["sales_dollars"].max() * 1.5])
    st.plotly_chart(style(fig, "Top 10 vendors by sales", "Label: sales · gross margin"), use_container_width=True)

st.subheader("Key findings")
cols = st.columns(3)
s = A.slow_moving_stock(vbs)
slow = s.loc[s["slow_moving"], "end_inventory_cost"].sum()
cols[0].markdown(f"**{money(slow)} of slow-moving stock**  \nYear-end stock (at cost) that would take more than "
                 f"180 days to sell. Clearing half would release about {money(slow / 2)} of cash.")
cols[1].markdown(f"**No volume discounts**  \nEvery product had one purchase price all year, whatever the order size. "
                 f"2% off the top 10 vendors would be worth about {money(0.02 * c['top_n_purchase_share'] * h['purchases'])} a year.")
cols[2].markdown(f"**{h['loss_making_products']} products sold below cost**  \nThey lost {money(-h['loss_making_amount'])}. "
                 f"The top 10 vendors supply {c['top_n_purchase_share']:.0%} of purchases.")
footer()
