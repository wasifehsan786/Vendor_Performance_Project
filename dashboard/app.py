"""Vendor Performance dashboard.  Run:  streamlit run dashboard/app.py"""

import streamlit as st

st.set_page_config(page_title="Vendor Performance", page_icon="📦", layout="wide")



def reset_filters() -> None:
    """Put every slider and selector back to its default."""
    st.session_state.clear()


pages = [
    st.Page("views/overview.py", title="Overview", icon=":material/dashboard:", default=True),
    st.Page("views/vendors.py", title="Vendor explorer", icon=":material/storefront:"),
    st.Page("views/products.py", title="Products and pricing", icon=":material/local_bar:"),
    st.Page("views/inventory.py", title="Inventory and cash", icon=":material/inventory_2:"),
]

with st.sidebar:
    st.markdown("### Vendor Performance")
    st.caption("Which vendors and products earn money, and where cash is tied up in slow stock. "
               "2024 data for an 80-store drinks retailer.")
    st.button("Reset filters", icon=":material/restart_alt:", on_click=reset_filters, use_container_width=True)

st.navigation(pages).run()

with st.sidebar:
    st.divider()
    st.caption("Built with Python, DuckDB SQL and Streamlit. Source code and analysis notebooks on GitHub.")
