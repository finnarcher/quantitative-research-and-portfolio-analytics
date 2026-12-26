import pandas as pd
import numpy as np

from src.data.ingest import TICKERS
from src.backtesting.schedule import rebalance_period
from src.research.risk import load_returns_matrix
from src.research.benchmark import compare_strategies
from src.portfolio.construction import (equal_weights,portfolio_returns)

def advance_one_day(weights, asset_returns):
    daily_return = weights @ asset_returns
    updated_weights = (weights * (1 + asset_returns)) / (1 + daily_return)
    return daily_return, updated_weights

def backtest(returns, target_weights, rebalance = None, transaction_cost_rate = 0.0):
    if rebalance not in (None, "daily", "monthly", "quarterly", "annual"):
        raise ValueError("Invalid rebalancing frequency")

    if not 0 <= transaction_cost_rate < 1:
        raise ValueError("Invalid transaction cost rate")

    dynamic = isinstance(target_weights, pd.DataFrame)

    if dynamic:
        if not target_weights.index.equals(returns.index):
            raise ValueError("Target dates and return dates must match")
        weights = target_weights.iloc[0].copy()
    else:
        weights = target_weights.copy()

    records = []
    previous_period = None

    for date, asset_returns in returns.iterrows():
        current_period = rebalance_period(date, rebalance)
        turnover = 0.0
        if previous_period is not None and current_period != previous_period:
            if dynamic:
                new_target = target_weights.loc[date]
            else:
                new_target = target_weights
            turnover = calculate_turnover(weights, new_target)
            weights = new_target.copy()

        cost = 2 * turnover * transaction_cost_rate
        gross_return, weights = advance_one_day(weights, asset_returns)
        net_return = (1 - cost) * (1 + gross_return) - 1
        records.append((gross_return, net_return, turnover, cost))
        previous_period = current_period

    return pd.DataFrame(records, index = returns.index, columns = ["gross_return", "net_return", "turnover", "cost"])

def calculate_turnover(current_weights, target_weights):
    return 0.5 * (target_weights - current_weights).abs().sum()

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")
    weights = equal_weights(TICKERS)

    daily = backtest(returns, weights, rebalance = "daily", transaction_cost_rate = 0.001)
    monthly = backtest(returns, weights, rebalance = "monthly", transaction_cost_rate = 0.001)
    buy_hold = backtest(returns, weights)
    
    strategies = {
        "SPY": returns["SPY"],
        "Daily Rebalanced": daily["net_return"],
        "Monthly Rebalanced": monthly["net_return"],
        "Buy and Hold": buy_hold["net_return"]
    }

    print(compare_strategies(strategies).round(4).to_string())

    print("\nTotal one-way turnover:")
    print(f"Daily: {daily['turnover'].sum():.2%}")
    print(f"Monthly: {monthly['turnover'].sum():.2%}")

    simulated_value = (1 + strategies["Buy and Hold"]).prod()
    expected_value = (1 + returns).prod() @ weights

    assert np.isclose(simulated_value, expected_value)

    print("\nBuy-and-hold validation passed.")

    assert np.allclose(daily["gross_return"], portfolio_returns(returns, weights))

    print("Daily rebalancing validation passed.")