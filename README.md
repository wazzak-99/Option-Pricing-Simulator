# Option Pricing Simulator

This web app is an interactive Black-Scholes option pricer that can price positions consisting of multiple legs, see their Greeks, and watch how the price and Greeks change as the variables (spot, strike, time, volatility, and interest rates) move.

### Important assumptions and limitations

The model assumes that the options are European and that the underlying stock pays no dividends. 

Moreover, for positions with multiple legs, the model assumes that all legs have the same volatility and interest rate. This is not true in real markets due to [volatility skew](https://en.wikipedia.org/wiki/Volatility_smile).

The model also carries over all the assumptions from Black-Scholes as this app derives all its results from the Black-Scholes model.

### Why did I build this app?

I built this app while working through the first half of Sheldon Natenberg's *Option Volatility and Pricing*.

The book explains how each Greek behaves intuitively, with very little maths. I found that changing the inputs myself and watching the price and Greeks respond made those ideas much clearer than reading about them. For example, I could see gamma grow taller and narrower around the strike as expiry got closer. 

Building it also meant implementing Black-Scholes and the Greeks from scratch, so I understand where every number on the screen comes from.

Check out the app [here](https://wazzak99-ops.streamlit.app/)!


