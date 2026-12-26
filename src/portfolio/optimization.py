import numpy as np
import pandas as pd

from scipy.optimize import minimize
from src.backtesting.schedule import rebalance_period
from src.portfolio.construction import portfolio_returns
from src.research.metrics import TRADING_DAYS, sharpe_ratio
from src.data.ingest import TICKERS
from src.research.risk import (load_returns_matrix,covariance_matrix)
from src.portfolio.construction import (equal_weights,portfolio_volatility)

def solve_long_only(objective, tickers):
    n = len(tickers)
    initial_weights = np.ones(n) / n
    constraints = {"type": "eq", "fun": lambda w: w.sum() - 1}
    bounds = [(0, 1)] * n

    result = minimize(objective, initial_weights, method = "SLSQP", bounds = bounds, constraints = constraints, options = {"ftol": 1e-9, "maxiter": 500})

    if not result.success:
        raise RuntimeError(f"Optimization failed: {result.message}; "f"objective={result.fun}; "f"weight sum={result.x.sum()}") 

    return pd.Series(result.x, index = tickers)

def minimum_variance_weights(covariance):
    tickers = covariance.columns
    sig = covariance.loc[tickers, tickers].to_numpy()

    def objective(w):
        return w @ sig @ w

    return solve_long_only(objective, tickers)

def estimate_expected_returns(returns):
    return returns.mean() * TRADING_DAYS

def maximum_sharpe_weights(expected_returns, covariance, risk_free_rate = 0.03):
    tickers = covariance.columns
    sig = covariance.loc[tickers, tickers].to_numpy()
    mu = expected_returns.loc[tickers].to_numpy()

    daily_rf = (1 + risk_free_rate) ** (1 / TRADING_DAYS) - 1
    annual_rf = daily_rf * TRADING_DAYS

    def objective(w):
        excess_return = w @ mu - annual_rf
        volatility = np.sqrt(w @ sig @ w)

        if volatility <= 0:
            return 1e10

        return -excess_return / volatility

    return solve_long_only(objective, tickers)

def rolling_optimization(returns, strategy = "minimum_variance", lookback = TRADING_DAYS, risk_free_rate = 0.03, rebalance = "monthly"):
    if strategy not in ("minimum_variance", "maximum_sharpe"):
        raise ValueError("Invalid optimization strategy")

    if lookback < 2 or len(returns) <= lookback:
        raise ValueError("Invalid lookback period")

    records = []
    previous_period = None
    weights = None

    for i in range(lookback, len(returns)):
        date = returns.index[i]
        current_period = rebalance_period(date, rebalance)
        if weights is None or current_period != previous_period:
            historical = returns.iloc[i - lookback:i]
            covariance = covariance_matrix(historical)
            if strategy == "minimum_variance":
                weights = minimum_variance_weights(covariance)
            else:
                expected_returns = estimate_expected_returns(historical)
                weights = maximum_sharpe_weights(expected_returns, covariance, risk_free_rate)
        records.append(weights.copy())
        previous_period = current_period

    return pd.DataFrame(records, index = returns.index[lookback:], columns = returns.columns)

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")
    covariance = covariance_matrix(returns)
    optimized = minimum_variance_weights(covariance)
    equal = equal_weights(TICKERS)

    print("Minimum-variance portfolio:")
    print(optimized.round(4))

    print(
        f"\nOptimized volatility: "
        f"{portfolio_volatility(optimized, covariance):.2%}"
    )

    print(
        f"Equal-weight volatility: "
        f"{portfolio_volatility(equal, covariance):.2%}"
    )

    assert np.isclose(optimized.sum(), 1.0)
    expected_returns = estimate_expected_returns(returns)

    max_sharpe = maximum_sharpe_weights(expected_returns, covariance)

    print("\nMaximum-Sharpe portfolio:")
    print(max_sharpe.round(4))

    print("\nHistorical Sharpe ratios:")

    for name, weights in {"Equal Weight": equal, "Minimum Variance": optimized, "Maximum Sharpe": max_sharpe}.items(): daily_returns = portfolio_returns(returns, weights)

    print(f"{name}: {sharpe_ratio(daily_returns, 0.03):.4f}")
    minimum_schedule = rolling_optimization(returns, strategy="minimum_variance")
    maximum_schedule = rolling_optimization(returns, strategy="maximum_sharpe")

    print("\nRolling minimum-variance weights:")
    print(minimum_schedule.head().round(4).to_string())

    print("\nRolling maximum-Sharpe weights:")
    print(maximum_schedule.head().round(4).to_string())

    assert np.allclose(minimum_schedule.sum(axis=1), 1.0)
    assert np.allclose(maximum_schedule.sum(axis=1), 1.0)

    print("\nRolling weight validation passed.")