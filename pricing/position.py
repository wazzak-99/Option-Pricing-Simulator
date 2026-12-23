"""
Calculates positions made of multiple legs, such as spreads, straddles and butterflies.

We calculate a position's value and Greeks by summing over its legs. This works
because the Greeks are derivatives, and the derivative of a sum is the sum of the
derivatives.
"""

from dataclasses import dataclass

from pricing.black_scholes import OptionType, price
from pricing.greeks import delta, gamma, rho, theta, vega

DAYS_PER_YEAR = 365

GREEKS = {"Delta": delta, "Gamma": gamma, "Vega": vega, "Theta": theta, "Rho": rho}


@dataclass
class Leg:
    """One leg in a position.

    `quantity` is positive for a long holding and negative for a short one.
    `option_type` is `None` for the underlying.
    `strike` and `days_to_expiry` are only needed for options.
    """

    quantity: float
    option_type: OptionType | None = None
    strike: float | None = None
    days_to_expiry: int | None = None


def leg_value(leg, S, r, sigma):
    """Return the value of one leg."""
    if leg.option_type is None:
        return leg.quantity * S

    T = leg.days_to_expiry / DAYS_PER_YEAR
    return leg.quantity * price(S, leg.strike, T, r, sigma, leg.option_type)


def leg_greeks(leg, S, r, sigma):
    """Return a dictionary of the Greeks of one leg."""
    if leg.option_type is None:
        # The underlying has delta one. All other Greeks are zero.
        return {name: leg.quantity if name == "Delta" else 0.0 for name in GREEKS}

    T = leg.days_to_expiry / DAYS_PER_YEAR
    return {
        name: leg.quantity * greek(S, leg.strike, T, r, sigma, leg.option_type)
        for name, greek in GREEKS.items()
    }


def position_value(legs, S, r, sigma):
    """Return the total value of all the legs."""
    return sum(leg_value(leg, S, r, sigma) for leg in legs)


def position_greeks(legs, S, r, sigma):
    """Return a dictionary of the net Greeks of all the legs."""
    totals = dict.fromkeys(GREEKS, 0.0)
    for leg in legs:
        for name, value in leg_greeks(leg, S, r, sigma).items():
            totals[name] += value
    return totals