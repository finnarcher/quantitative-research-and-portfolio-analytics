import numpy as np
import pandas as pd
import pytest

from src.research.metrics import (TRADING_DAYS, annualized_return, annualized_volatility, sharpe_ratio, maximum_drawdown)
from src.research.risk import (covariance_matrix, correlation_matrix)


def test_annualized_return():
    returns = pd.Series([0.001] * 252)
    expected = 1.001 ** 252 - 1
    assert annualized_return(returns) == pytest.approx(expected)


def test_annualized_volatility():
    returns = pd.Series([0.01, -0.01])
    expected = np.sqrt(252) * np.sqrt(2) * 0.01
    assert annualized_volatility(returns) == pytest.approx(expected)


def test_sharpe_ratio():
    returns = pd.Series([0.01, 0.03])
    expected = np.sqrt(504)
    assert sharpe_ratio(returns, risk_free_rate = 0.0) == pytest.approx(expected)

def test_sharpe_nonzero_risk_free_rate():
    returns = pd.Series([0.01, 0.03])
    daily_rf = 1.03 ** (1 / TRADING_DAYS) - 1
    expected = (np.sqrt(TRADING_DAYS) * (0.02 - daily_rf) / (np.sqrt(2) * 0.01))
    assert sharpe_ratio(returns, risk_free_rate = 0.03) == pytest.approx(expected)


def test_maximum_drawdown():
    returns = pd.Series([0.10, -0.25, 0.10])
    assert maximum_drawdown(returns) == pytest.approx(-0.25)


def test_covariance_and_correlation():
    returns = pd.DataFrame({
        "A": [0.01, 0.02, 0.03],
        "B": [-0.01, -0.02, -0.03]
    })
    assert correlation_matrix(returns).loc["A", "B"] == pytest.approx(-1)
    assert covariance_matrix(returns).loc["A", "B"] == pytest.approx(-0.0252)