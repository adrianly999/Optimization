import numpy as np
import pandas as pd
from .optimizer import mean_variance_opt

def frontier(returns: pd.DataFrame, lambdas=None):
    if lambdas is None:
        lambdas = np.logspace(-2, 2, 30)

    mu = returns.mean().values
    Sigma = returns.cov().values

    pts = []
    for lam in lambdas:
        w, assets = mean_variance_opt(returns, risk_aversion=float(lam), w_max=0.05)
        port_ret = float(mu @ w)
        port_vol = float(np.sqrt(w @ Sigma @ w))
        pts.append((lam, port_vol, port_ret, w))

    return assets, pts
