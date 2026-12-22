"""
Black-Scholes pricing for European options on a non-dividend-paying stock.

Inputs used:
    S      spot price of the stock today
    K      strike price
    T      time to expiry, in years
    r      risk-free interest rate, continuously compounded (0.05 = 5%)
    sigma  annualised volatility (0.20 = 20%)
"""

from enum import StrEnum

import numpy as np
from scipy.stats import norm


class OptionType(StrEnum):
    """The two kinds of option we can price."""

    CALL = "call"
    PUT = "put"


def d1_d2(S, K, T, r, sigma):
    """Return d1 and d2.

    d1 and d2 are z-scores important to Black-Scholes as it is used to calculate 
    the option's price and all of its Greeks (gamma, vega, etc.)

    N(d1) gives the delta for a call; the delta for a put is N(d1) - 1.

    N(d2) gives the risk-neutral probability the call finishes ITM.
    """
    # Standard deviation of the log return over the option's life.
    total_vol = sigma * np.sqrt(T)

    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / total_vol
    d2 = d1 - total_vol
    return d1, d2


def price(S, K, T, r, sigma, option_type):
    """Return the theoretical value of a European call or put."""
    option_type = OptionType(option_type)

    d1, d2 = d1_d2(S, K, T, r, sigma)

    # The strike is only paid at expiry, so discount it back to today.
    discounted_strike = K * np.exp(-r * T)

    if option_type == OptionType.CALL:
        # The price of a call is the value of the stock received 
        # minus the value of the strike paid.
        return S * norm.cdf(d1) - discounted_strike * norm.cdf(d2)

    # The price of a put is the reverse: the value of the strike
    # minus the value of the stock.
    return discounted_strike * norm.cdf(-d2) - S * norm.cdf(-d1)