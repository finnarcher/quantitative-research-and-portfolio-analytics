import numpy as np
import pandas as pd
import pytest

from src.portfolio.construction import (equal_weights, portfolio_returns, portfolio_variance, portfolio_volatility)

def test_equal_weights():
    weights = equal_weights(["A", "B", "C", "D"])
    assert weights.sum() == pytest.approx(1.0)
    assert (weights == 0.25).all()

def test_portfolio_returns():
    returns = pd.DataFrame({"A": [0.10, -0.05], "B": [0.02, 0.03]})
    weights = pd.Series({"A": 0.75, "B": 0.25})
    result = portfolio_returns(returns, weights)
    assert result.iloc[0] == pytest.approx(0.08)
    assert result.iloc[1] == pytest.approx(-0.03)

def test_portfolio_risk():
    weights = pd.Series({"A": 0.5, "B": 0.5})
    covariance = pd.DataFrame([[0.04, 0.0], [0.0, 0.01]], index=["A", "B"], columns=["A", "B"])
    expected_variance = 0.0125

    assert portfolio_variance(weights, covariance) == pytest.approx(expected_variance)
    assert portfolio_volatility(weights, covariance) == pytest.approx(np.sqrt(expected_variance))

def test_invalid_weights():
    returns = pd.DataFrame({"A": [0.10], "B": [0.02]})
    weights = pd.Series({"A": 0.5, "B": 0.3})

    with pytest.raises(ValueError):
        portfolio_returns(returns, weights)