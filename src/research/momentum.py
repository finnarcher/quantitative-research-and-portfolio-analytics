import numpy as np

from src.data.ingest import TICKERS
from src.research.risk import load_returns_matrix
from src.backtesting.engine import backtest
from src.portfolio.construction import equal_weights
from src.research.benchmark import compare_strategies
from src.research.visualization import plot_cumulative_performance
from src.research.metrics import TRADING_DAYS


def momentum_scores(returns, lookback = TRADING_DAYS // 2):
    log_returns = np.log1p(returns)
    cumulative_log_returns = log_returns.rolling(window = lookback).sum()
    scores = np.expm1(cumulative_log_returns)
    return scores.shift(1)

def momentum_weights(scores, top_n = 3):
    if not 1 <= top_n <= scores.shape[1]:
        raise ValueError("Invalid number of selected assets")

    scores = scores.dropna()
    ranks = scores.rank(axis = 1, ascending = False, method = "first")
    selected = ranks <= top_n
    return selected.astype(float) / top_n

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")
    scores = momentum_scores(returns)
    print(scores.dropna().head().round(4).to_string())
    weights = momentum_weights(scores)

    print("\nMomentum target weights:")
    print(weights.head(10).round(4).to_string())

    assert np.allclose(weights.sum(axis=1), 1.0)

    print("\nWeight validation passed.")
    eligible_returns = returns.loc[weights.index]

    result = backtest(eligible_returns, weights, rebalance = "monthly", transaction_cost_rate=0.001)

    print("\nMomentum backtest:")
    print(result.head().to_string())
    baseline_weights = equal_weights(TICKERS)

    baseline = backtest(eligible_returns, baseline_weights, rebalance = "monthly", transaction_cost_rate = 0.001)
    buy_hold = backtest(eligible_returns, baseline_weights)

    strategies = {
        "SPY": eligible_returns["SPY"],
        "Equal Weight": baseline["net_return"],
        "Buy and Hold": buy_hold["net_return"],
        "Momentum": result["net_return"]
    }

    print("\nStrategy comparison:")
    print(compare_strategies(strategies).round(4).to_string())

    print("\nTotal one-way turnover:")
    print(f"Equal Weight: {baseline['turnover'].sum():.2%}")
    print(f"Momentum: {result['turnover'].sum():.2%}")

    plot_cumulative_performance(strategies)