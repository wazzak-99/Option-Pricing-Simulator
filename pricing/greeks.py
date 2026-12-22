"""
The Greeks measure how an option's price reacts to changes in its inputs

Inputs are the same as in black_scholes.py. Units are:
    delta  per $1 rise in the stock
    gamma  change in delta per $1 rise in the stock
    vega   per 1 percentage point rise in volatility 
    theta  per calendar day that passes
    rho    per 1 percentage point rise in the interest rate 
"""

import numpy as np
from scipy.stats import norm

from pricing.black_scholes import OptionType, d1_d2

DAYS_PER_YEAR = 365


def delta(S, K, T, r, sigma, option_type):
    """Return the change in option price per $1 rise in the stock."""
    option_type = OptionType(option_type)
    d1, _ = d1_d2(S, K, T, r, sigma)

    if option_type == OptionType.CALL:
        return norm.cdf(d1)
    return norm.cdf(d1) - 1


def gamma(S, K, T, r, sigma, option_type=None):
    """Return the change in delta per $1 rise in the stock.

    Calls and puts with the same strike and expiry have the same gamma,
    so `option_type` is ignored.
    """
    d1, _ = d1_d2(S, K, T, r, sigma)
    return norm.pdf(d1) / (S * sigma * np.sqrt(T))


def vega(S, K, T, r, sigma, option_type=None):
    """Return the change in option price per 1pp rise in volatility.

    Calls and puts with the same strike and expiry have the same vega,
    so `option_type` is ignored.
    """
    d1, _ = d1_d2(S, K, T, r, sigma)
    return S * norm.pdf(d1) * np.sqrt(T) / 100


def theta(S, K, T, r, sigma, option_type):
    """Return the change in option price as one calendar day passes."""
    option_type = OptionType(option_type)
    d1, d2 = d1_d2(S, K, T, r, sigma)

    # The time value lost because the stock has less time left to make a big move.
    decay = -S * norm.pdf(d1) * sigma / (2 * np.sqrt(T))

    # As expiry gets closer, the strike's present value rises.
    # This hurts the call, since you pay the strike, and helps the put, since
    # you receive the strike.
    interest = r * K * np.exp(-r * T)

    if option_type == OptionType.CALL:
        yearly = decay - interest * norm.cdf(d2)
    else:
        yearly = decay + interest * norm.cdf(-d2)
    return yearly / DAYS_PER_YEAR


def rho(S, K, T, r, sigma, option_type):
    """Return the change in option price per 1pp rise in interest rates."""
    option_type = OptionType(option_type)
    _, d2 = d1_d2(S, K, T, r, sigma)
    discounted_strike = K * np.exp(-r * T)

    # Higher rates shrink the strike's present value.
    # This helps calls and hurts puts.
    if option_type == OptionType.CALL:
        return T * discounted_strike * norm.cdf(d2) / 100
    return -T * discounted_strike * norm.cdf(-d2) / 100