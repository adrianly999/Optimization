import numpy as np
import matplotlib.pyplot as plt

from src.data_loader import load_prices
from src.returns import compute_returns
from src.frontier import frontier

prices = load_prices()
rets = compute_returns(prices)

assets, pts = frontier(rets)

vols = [p[1] for p in pts]
rets_ = [p[2] for p in pts]

plt.figure()
plt.plot(vols, rets_)
plt.xlabel("Volatility")
plt.ylabel("Expected Return")
plt.title("Efficient Frontier (Mean-Variance, Long-only, w_max=0.05)")
plt.show()
