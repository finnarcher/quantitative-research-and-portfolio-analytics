from src.data.ingest import TICKERS
from src.research.risk import load_returns_matrix
from src.research.momentum import momentum_scores, momentum_weights
from src.portfolio.optimization import rolling_optimization
from src.portfolio.construction import equal_weights
from src.backtesting.engine import backtest
from src.research.benchmark import compare_strategies
from src.research.visualization import plot_cumulative_performance
from src.research.metrics import TRADING_DAYS


def run_experiment(returns, rebalance = "monthly", transaction_cost_rate = 0.001, risk_free_rate = 0.03):
    minimum = rolling_optimization(returns, strategy = "minimum_variance", rebalance = rebalance, lookback = TRADING_DAYS)
    maximum = rolling_optimization(returns, strategy = "maximum_sharpe", rebalance = rebalance, lookback = TRADING_DAYS, risk_free_rate = risk_free_rate)

    momentum = momentum_weights(momentum_scores(returns, lookback = TRADING_DAYS // 2))
    eligible_returns = returns.loc[minimum.index]
    momentum = momentum.loc[eligible_returns.index]
    equal = equal_weights(returns.columns)
    targets = {
        "Equal Weight": equal,
        "Momentum": momentum,
        "Minimum Variance": minimum,
        "Maximum Sharpe": maximum
    }
    backtests = {}
    for name, weights in targets.items():
        backtests[name] = backtest(eligible_returns, weights, rebalance = rebalance, transaction_cost_rate = transaction_cost_rate)

    backtests["Buy and Hold"] = backtest(eligible_returns, equal)

    strategies = {"SPY": eligible_returns["SPY"]}

    for name, result in backtests.items():
        strategies[name] = result["net_return"]

    return strategies, backtests

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")

    strategies, backtests = run_experiment(returns)

    print("\nStrategy performance:")
    print(compare_strategies(strategies).round(4).to_string())

    print("\nTotal one-way turnover:")

    for name, result in backtests.items():
        print(f"{name}: {result['turnover'].sum():.2%}")

    plot_cumulative_performance(strategies)