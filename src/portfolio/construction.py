import numpy as np
import pandas as pd

from src.data.ingest import TICKERS
from src.research.risk import load_returns_matrix
from src.research.risk import covariance_matrix
from src.research.metrics import annualized_volatility

def equal_weights(tickers):
    return pd.Series(1 / len(tickers), index = tickers)

def portfolio_returns(returns, weights):
    if set(returns.columns) != set(weights.index):
        raise ValueError("Assets and weightings do not match.")
    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("Portfolio weights must sum to 1.")
    if (weights < 0).any():
        raise ValueError("Negative weights are not allowed.")
    
    return returns @ weights

def portfolio_variance(weights, covariance):
    return weights @ covariance @ weights

def portfolio_volatility(weights, covariance):
    return np.sqrt(portfolio_variance(weights, covariance))

if __name__ == "__main__":
    returns = load_returns_matrix( TICKERS, "2019-01-01", "2025-01-01")
    weights = equal_weights(TICKERS)
    portfolio = portfolio_returns(returns, weights)

    print("Portfolio weights:")
    print(weights)

    print("\nPortfolio daily returns:")
    print(portfolio.head(10))
    
    covariance = covariance_matrix(returns)
    theoretical_volatility = portfolio_volatility(weights, covariance)
    historical_volatility = annualized_volatility(portfolio)

    print(f"\nMatrix-based volatility: {theoretical_volatility:.4%}")
    print(f"Direct volatility: {historical_volatility:.4%}")

    assert np.isclose(theoretical_volatility, historical_volatility)