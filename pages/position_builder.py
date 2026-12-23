import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from pricing.black_scholes import OptionType
from pricing.position import GREEKS, Leg, position_greeks, position_value

STOCK = "Stock"

# Default position is the long straddle.
STARTING_LEGS = pd.DataFrame(
    {
        "Quantity": [1.0, 1.0],
        "Type": ["Call", "Put"],
        "Strike": [100.0, 100.0],
        "Days to expiry": [365, 365],
    }
)


def to_leg(row):
    """Turn one row of the table into a Leg, or `None` if the row isn't finished."""
    if pd.isna(row["Quantity"]) or pd.isna(row["Type"]):
        return None
    if row["Type"] == STOCK:
        return Leg(quantity=row["Quantity"])
    if pd.isna(row["Strike"]) or pd.isna(row["Days to expiry"]):
        return None
    return Leg(
        quantity=row["Quantity"],
        option_type=OptionType(row["Type"].lower()),
        strike=row["Strike"],
        days_to_expiry=int(row["Days to expiry"]),
    )


st.title("Position builder")

S = st.sidebar.slider("Spot price", 50.0, 150.0, 100.0)
vol = st.sidebar.slider("Volatility (%)", 1.0, 100.0, 20.0)
rate = st.sidebar.slider("Interest rate (%)", 0.0, 10.0, 5.0)
sigma = vol / 100
r = rate / 100

st.caption("Negative quantities indicate short legs. The strike and days to expiry are ignored for stock.")
table = st.data_editor(
    STARTING_LEGS,
    num_rows="dynamic",
    hide_index=True,
    column_config={
        "Quantity": st.column_config.NumberColumn(required=True),
        "Type": st.column_config.SelectboxColumn(
            options=["Call", "Put", STOCK], required=True
        ),
        "Strike": st.column_config.NumberColumn(min_value=1.0),
        "Days to expiry": st.column_config.NumberColumn(min_value=1, step=1),
    },
)

legs = [leg for leg in table.apply(to_leg, axis=1) if leg is not None]
if not legs:
    st.info("Needs at least 1 leg.")
    st.stop()

# Value and net Greeks at the current slider values.
columns = st.columns(len(GREEKS) + 1)
columns[0].metric("Value", f"{position_value(legs, S, r, sigma):.2f}")
for column, (name, value) in zip(columns[1:], position_greeks(legs, S, r, sigma).items()):
    column.metric(name, f"{value:.4f}")

y_name = st.selectbox("Plot against spot price", ["P&L", *GREEKS])

x_values = np.linspace(50, 150, 300)
if y_name == "P&L":
    # Profit or loss if the stock jumped to each spot price right now.
    y_values = position_value(legs, x_values, r, sigma) - position_value(legs, S, r, sigma)
else:
    y_values = position_greeks(legs, x_values, r, sigma)[y_name]

# A position with only stock gives a single number, so build an array with the same shape as `x_values`.
y_values = np.broadcast_to(y_values, x_values.shape)

figure = go.Figure()
figure.add_scatter(x=x_values, y=y_values, line=dict(color="#257de0", width=2))
figure.add_hline(y=0, line_color="gray", line_width=1)
figure.add_vline(x=S, line_dash="dot", line_color="gray")
figure.update_layout(xaxis_title="Spot price", yaxis_title=y_name, hovermode="x")
st.plotly_chart(figure)