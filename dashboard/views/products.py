import plotly.graph_objects as go
import streamlit as st
from common import A, NEGATIVE, NEUTRAL, ORANGE, TEXT, footer, kpis, load, money, style

d = load()
vbs = d["vendor_brand_summary"]
h = A.headline(vbs)

st.title("Products and pricing")
st.caption("Brands that earn a high margin but barely sell, and products sold below cost.")

low_q = st.slider("“Low sales” means the bottom … of brands by sales", 5, 30, 15, step=5, format="%d%%") / 100
high_q = 1 - st.slider("“High margin” means the top … of brands by margin", 5, 30, 15, step=5, format="%d%%") / 100
cand, sales_cut, margin_cut = A.promotion_candidates(vbs, low_q, high_q)
bp = A.brand_performance(vbs)

kpis([
    ("Brands sold", f"{len(bp):,}", "Product names, all bottle sizes together"),
    ("Promotion candidates", f"{len(cand):,}", f"Sales under {money(sales_cut)} and margin over {margin_cut:.0%}"),
    ("Products sold below cost", f"{h['loss_making_products']}", None),
    ("Loss on those products", money(-h["loss_making_amount"]), None),
])

rest = bp[~bp["description"].isin(cand["description"])]
fig = go.Figure()
fig.add_trace(go.Scattergl(
    x=rest["sales_dollars"], y=rest["gross_margin"], mode="markers", name="Other brands",
    marker={"color": NEUTRAL, "size": 4, "opacity": 0.35}, text=rest["description"],
    hovertemplate="%{text}<br>Sales $%{x:,.0f}<br>Margin %{y:.1%}<extra></extra>"))
fig.add_trace(go.Scattergl(
    x=cand["sales_dollars"], y=cand["gross_margin"], mode="markers", name="Promotion candidates",
    marker={"color": ORANGE, "size": 7}, text=cand["description"],
    hovertemplate="%{text}<br>Sales $%{x:,.0f}<br>Margin %{y:.1%}<extra></extra>"))
fig.add_vline(x=sales_cut, line_dash="dash", line_color="#9c9c9c")
fig.add_hline(y=margin_cut, line_dash="dash", line_color="#9c9c9c")
fig.update_xaxes(type="log", tickprefix="$", tickformat="~s", title="Sales in 2024 (log scale)")
fig.update_yaxes(tickformat=".0%", range=[-0.5, 0.9], title="Gross margin")
st.plotly_chart(style(fig, "High-margin brands that barely sell", "Each dot is a brand; hover for its name", height=480),
                use_container_width=True)

left, right = st.columns(2)
with left:
    st.markdown("**Promotion candidates**")
    st.dataframe(cand[["description", "vendor_name", "sales_dollars", "gross_margin"]], hide_index=True,
                 use_container_width=True, height=380, column_config={
                     "description": "Brand", "vendor_name": "Vendor",
                     "sales_dollars": st.column_config.NumberColumn("Sales", format="$%.0f"),
                     "gross_margin": st.column_config.NumberColumn("Margin", format="percent")})
with right:
    loss = vbs[vbs["gross_profit"] < 0].nsmallest(12, "gross_profit").iloc[::-1]
    labels = loss["description"] + " (" + loss["size"].fillna("") + ")"
    fig = go.Figure(go.Bar(
        x=loss["gross_profit"], y=labels, orientation="h", marker_color=NEGATIVE,
        customdata=list(zip(loss["unit_cost"], loss["sales_dollars"] / loss["sales_qty"])),
        hovertemplate="%{y}<br>Loss $%{x:,.0f}<br>Cost $%{customdata[0]:.2f}, sold at $%{customdata[1]:.2f}<extra></extra>"))
    fig.update_xaxes(tickprefix="$", tickformat="~s")
    st.plotly_chart(style(fig, "Largest losses: products sold below cost", "Hover for cost and selling price", height=430),
                    use_container_width=True)
footer()
