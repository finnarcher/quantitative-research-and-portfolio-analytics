import pandas as pd
import pytest

from src.research.momentum import (momentum_scores,momentum_weights)
from src.backtesting.engine import backtest

def test_momentum_scores():
    returns = pd.DataFrame({"A": [0.10, 0.20, 0.40, 0.0]})
    scores = momentum_scores(returns, lookback = 2)
    assert scores["A"].iloc[2] == pytest.approx(0.32)
    returns.loc[2, "A"] = -0.50
    updated_scores = momentum_scores(returns, lookback=2)
    assert updated_scores["A"].iloc[2] == pytest.approx(0.32)

def test_momentum_weights():
    scores = pd.DataFrame({"A": [0.20], "B": [0.10], "C": [-0.05]})
    weights = momentum_weights(scores, top_n = 2)
    assert weights["A"].iloc[0] == pytest.approx(0.5)
    assert weights["B"].iloc[0] == pytest.approx(0.5)
    assert weights["C"].iloc[0] == pytest.approx(0.0)

def test_dynamic_backtest():
    dates = ["2024-01-31", "2024-02-01"]
    returns = pd.DataFrame({"A": [0.0, 0.10], "B": [0.0, 0.05]}, index = dates)
    weights = pd.DataFrame({"A": [1.0, 0.0], "B": [0.0, 1.0]}, index = dates)
    result = backtest(returns, weights, rebalance = "monthly", transaction_cost_rate=0.001)
    assert result["turnover"].iloc[1] == pytest.approx(1.0)
    assert result["gross_return"].iloc[1] == pytest.approx(0.05)
    assert result["net_return"].iloc[1] == pytest.approx(0.0479)