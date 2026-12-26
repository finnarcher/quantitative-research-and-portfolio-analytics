import numpy as np
import pandas as pd
import pytest

from src.portfolio.optimization import (minimum_variance_weights, maximum_sharpe_weights, rolling_optimization)
from src.backtesting.engine import backtest

def test_minimum_variance():
    covariance = pd.DataFrame(
        [[0.04, 0.0],
         [0.0, 0.01]],
        index = ["A", "B"],
        columns = ["A", "B"]
    )

    weights = minimum_variance_weights(covariance)

    assert weights["A"] == pytest.approx(0.2, abs = 1e-5)
    assert weights["B"] == pytest.approx(0.8, abs = 1e-5)
    assert weights.sum() == pytest.approx(1.0)

def test_maximum_sharpe():
    covariance = pd.DataFrame(
        [[0.04, 0.0],
         [0.0, 0.01]],
        index = ["A", "B"],
        columns = ["A", "B"]
    )

    expected_returns = pd.Series({"A": 0.08, "B": 0.04})

    weights = maximum_sharpe_weights(expected_returns, covariance, risk_free_rate = 0.0)

    assert weights["A"] == pytest.approx(1/3, abs = 1e-5)
    assert weights["B"] == pytest.approx(2/3, abs = 1e-5)

def test_rolling_optimization():
    returns = pd.DataFrame(
        {
            "A": [0.01, 0.02, -0.01, 0.03, -0.02],
            "B": [-0.01, 0.01, 0.02, 0.005, -0.01]
        },
        index=[
            "2024-01-29",
            "2024-01-30",
            "2024-01-31",
            "2024-02-01",
            "2024-02-02"
        ]
    )

    original = rolling_optimization(returns, lookback = 3)
    returns.loc["2024-02-01", "A"] = 0.40
    modified = rolling_optimization(returns, lookback = 3)
    assert np.allclose(original.iloc[0], modified.iloc[0])
    assert np.allclose(original.iloc[0], original.iloc[1])

def test_rebalancing_frequencies():
    returns = pd.DataFrame(
        {
            "A": [0.20, 0.0, 0.0, 0.0],
            "B": [-0.20, 0.0, 0.0, 0.0]
        },
        index=[
            "2024-01-31",
            "2024-02-01",
            "2024-04-01",
            "2025-01-02"
        ]
    )

    weights = pd.Series({"A": 0.5, "B": 0.5})
    quarterly = backtest(returns, weights, rebalance = "quarterly")
    annual = backtest(returns, weights, rebalance = "annual")
    daily = backtest(returns, weights, rebalance = "daily")

    assert np.allclose(daily["turnover"], [0, 0.1, 0, 0])
    assert np.allclose(quarterly["turnover"], [0, 0, 0.1, 0])
    assert np.allclose(annual["turnover"], [0, 0, 0, 0.1])