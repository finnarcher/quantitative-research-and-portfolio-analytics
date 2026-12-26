import pandas as pd

from src.data.ingest import TICKERS
from src.research.visualization import plot_cumulative_performance
from src.research.risk import load_returns_matrix
from src.portfolio.construction import (equal_weights, portfolio_returns)
from src.research.metrics import (annualized_return, annualized_volatility, sharpe_ratio, maximum_drawdown)

def evaluate_strategy(returns, risk_free_rate = 0.03):
    return {
        "Annualized Return": annualized_return(returns),
        "Annualized Volatility": annualized_volatility(returns),
        "Sharpe Ratio": sharpe_ratio(returns, risk_free_rate),
        "Maximum Drawdown": maximum_drawdown(returns)
    }

def compare_strategies(strategies, risk_free_rate = 0.03):
    results = {}

    for name, returns in strategies.items():
        results[name] = evaluate_strategy(returns, risk_free_rate)

    return pd.DataFrame(results).T

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")
    weights = equal_weights(TICKERS)

    strategies = {
        "SPY": returns["SPY"],
        "Equal Weight": portfolio_returns(returns, weights)
    }

    results = compare_strategies(strategies)

    print(results.round(4))
    plot_cumulative_performance(strategies)