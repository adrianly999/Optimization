import pandas as pd

def compute_returns(price_df: pd.DataFrame):
    prices = price_df.pivot(index="date", columns="ticker", values="adj_close")
    returns = prices.pct_change().dropna()
    return returns
