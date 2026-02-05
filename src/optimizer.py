import cvxpy as cp
import numpy as np

def mean_variance_with_te(returns, benchmark_weights, risk_aversion=8.0, w_max=0.05, te_max=0.05):
    """
    benchmark_weights: dict like {"SPY": 1.0} or {"SPY":0.6,"IEF":0.4}
    te_max: tracking error limit (same periodicity as returns; e.g., daily TE)
    """
    assets = returns.columns.tolist()
    n = len(assets)

    mu = returns.mean().values
    Sigma = returns.cov().values

    w_b = np.zeros(n)
    idx = {a:i for i,a in enumerate(assets)}
    for k,v in benchmark_weights.items():
        if k in idx:
            w_b[idx[k]] = float(v)

    w = cp.Variable(n)

    objective = cp.Minimize(0.5 * cp.quad_form(w, Sigma) - risk_aversion * (mu @ w))

    constraints = [
        cp.sum(w) == 1,
        w >= 0,
        w <= w_max,
        cp.quad_form(w - w_b, Sigma) <= te_max**2  # TE constraint
    ]

    prob = cp.Problem(objective, constraints)
    prob.solve()

    return w.value, assets
