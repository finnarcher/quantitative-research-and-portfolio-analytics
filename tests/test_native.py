import pytest

from src.pricing.native import (bond_price, bond_analytics, option_analytics, monte_carlo)


def test_native_bond_price():
    assert bond_price(1000, 0.05, 0.05, 10) == pytest.approx(1000)


def test_native_bond_analytics():
    result = bond_analytics(1000, 0.0, 0.05, 10, 2)

    expected_duration = 5 / 1.025
    expected_convexity = 110 / (4 * 1.025**2)

    assert result.modified_duration == pytest.approx(expected_duration)
    assert result.convexity == pytest.approx(expected_convexity)


def test_native_options():
    result = option_analytics(100, 100, 0.05, 0.20, 1)

    assert result.price == pytest.approx(10.45058357)
    assert result.delta == pytest.approx(0.63683065)


def test_native_monte_carlo():
    first = monte_carlo(100, 100, 0.05, 0.20, 1)
    second = monte_carlo(100, 100, 0.05, 0.20, 1)

    assert first.price == second.price
    assert first.standard_error > 0
    assert first.lower_95 < first.price < first.upper_95

    assert abs(first.price - 10.45058357) < 6 * first.standard_error


def test_native_invalid_input():
    with pytest.raises(ValueError):
        bond_price(-1000, 0.05, 0.05, 10)