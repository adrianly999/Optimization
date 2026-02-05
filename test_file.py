import numpy as np

from src.data_loader import load_prices
from src.returns import compute_returns
from src.optimizer import mean_variance_with_te

prices = load_prices()

rets = compute_returns(prices)

rets = rets.last("5Y")

te_daily = 0.05 / np.sqrt(252)

weights, assets = mean_variance_with_te(
    rets,
    benchmark_weights={"SPY": 1.0},
    risk_aversion=8,
    w_max=0.05,
    te_max=te_daily,
)

for a, w in zip(assets, weights):
    print(f"{a}: {w:.2%}")

print("Assets in optimization:", assets)
