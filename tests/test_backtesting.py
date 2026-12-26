import pandas as pd
import pytest

from src.backtesting.engine import (advance_one_day, calculate_turnover, backtest)

def test_weight_drift():
    weights = pd.Series({"A": 0.5, "B": 0.5})
    returns = pd.Series({"A": 0.10, "B": -0.10})
    daily_return, updated = advance_one_day(weights, returns)

    assert daily_return == pytest.approx(0.0)
    assert updated["A"] == pytest.approx(0.55)
    assert updated["B"] == pytest.approx(0.45)
    assert updated.sum() == pytest.approx(1.0)

def test_turnover():
    current = pd.Series({"A": 0.6, "B": 0.4})
    target = pd.Series({"A": 0.5, "B": 0.5})
    assert calculate_turnover(current, target) == pytest.approx(0.1)

def test_monthly_rebalancing():
    returns = pd.DataFrame({"A": [0.20, 0.00, 0.10], "B": [-0.20, 0.00, 0.00]}, index=["2024-01-30", "2024-01-31", "2024-02-01"])
    weights = pd.Series({"A": 0.5, "B": 0.5})
    result = backtest(returns, weights, rebalance = "monthly", transaction_cost_rate = 0.001)

    assert result["turnover"].iloc[0] == pytest.approx(0.0)
    assert result["turnover"].iloc[1] == pytest.approx(0.0)
    assert result["turnover"].iloc[2] == pytest.approx(0.1)

    assert result["cost"].iloc[2] == pytest.approx(0.0002)
    assert result["gross_return"].iloc[2] == pytest.approx(0.05)
    assert result["net_return"].iloc[2] == pytest.approx(0.04979)

def test_buy_and_hold():
    returns = pd.DataFrame({"A": [0.20, 0.10], "B": [-0.20, 0.00]}, index=["2024-01-31", "2024-02-01"])
    weights = pd.Series({"A": 0.5, "B": 0.5})
    result = backtest(returns, weights)

    assert result["turnover"].sum() == pytest.approx(0.0)
    assert result["net_return"].iloc[1] == pytest.approx(0.06)