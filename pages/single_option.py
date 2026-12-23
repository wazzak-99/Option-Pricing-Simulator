import numpy as np
import plotly.graph_objects as go
import streamlit as st

from pricing.black_scholes import OptionType, price
from pricing.greeks import delta, gamma, rho, theta, vega

DAYS_PER_YEAR = 365

# y-axis
MEASURES = {
    "Price": price,
    "Delta": delta,
    "Gamma": gamma,
    "Vega": vega,
    "Theta": theta,
    "Rho": rho,
}

# x-axis, and their ranges
RANGES = {
    "Spot price": (50, 150),
    "Strike": (50, 150),
    "Days to expiry": (1, 730),
    "Volatility (%)": (1, 100),
    "Interest rate (%)": (0, 10),
}

# Number of decimal places to show for each measure.
DECIMALS = {"Price": 2, "Delta": 3, "Gamma": 4, "Vega": 3, "Theta": 4, "Rho": 3}

LINE_STYLES = {
    OptionType.CALL: dict(color="#257de0", width=2),
    OptionType.PUT: dict(color="#f47230", width=2, dash="dash"),
}


def evaluate(measure, settings, option_type):
    """Convert units, then calculate the measure."""
    return MEASURES[measure](
        S=settings["Spot price"],
        K=settings["Strike"],
        T=settings["Days to expiry"] / DAYS_PER_YEAR,
        r=settings["Interest rate (%)"] / 100,
        sigma=settings["Volatility (%)"] / 100,
        option_type=option_type,
    )


st.title("Single option")

settings = {
    "Spot price": st.sidebar.slider("Spot price", 50.0, 150.0, 100.0),
    "Strike": st.sidebar.slider("Strike", 50.0, 150.0, 100.0),
    "Days to expiry": st.sidebar.slider("Days to expiry", 1, 730, 365),
    "Volatility (%)": st.sidebar.slider("Volatility (%)", 1.0, 100.0, 20.0),
    "Interest rate (%)": st.sidebar.slider("Interest rate (%)", 0.0, 10.0, 5.0),
}

# Display table for MEASURES.
# One card per option type, with a metric for each measure.
for option_type in OptionType:
    with st.container(border=True):
        st.markdown(f"**{option_type.title()}**")
        for column, measure in zip(st.columns(len(MEASURES)), MEASURES):
            value = evaluate(measure, settings, option_type)
            column.metric(measure, f"{value:.{DECIMALS[measure]}f}")

left, right = st.columns(2)
y_name = left.selectbox("Plot", list(MEASURES))
x_name = right.selectbox("Against", list(RANGES))

x_values = np.linspace(*RANGES[x_name], 300)

# Swap one setting for the whole range of x values and fix the rest.
curve_settings = settings | {x_name: x_values}

figure = go.Figure()
for option_type in OptionType:
    figure.add_scatter(
        x=x_values,
        y=evaluate(y_name, curve_settings, option_type),
        name=option_type.title(),
        line=LINE_STYLES[option_type],
    )

# The current value is shown as a dotted vertical line.
figure.add_vline(x=settings[x_name], line_dash="dot", line_color="gray")
figure.update_layout(xaxis_title=x_name, yaxis_title=y_name, hovermode="x unified")

st.plotly_chart(figure)