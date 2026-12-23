import streamlit as st

st.set_page_config(page_title="Option Pricing Simulator", layout="wide")

pages = [
    st.Page("pages/single_option.py", title="Single option"),
    st.Page("pages/position_builder.py", title="Position builder"),
]

st.navigation(pages).run()