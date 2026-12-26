from pathlib import Path

import pandas as pd

from src.data.ingest import TICKERS
from src.research.risk import load_returns_matrix
from src.research.metrics import TRADING_DAYS
from src.portfolio.optimization import (minimum_variance_weights, maximum_sharpe_weights, estimate_expected_returns)
from src.backtesting.engine import calculate_turnover


def optimize_portfolios(expected_returns, covariance):
    return {"Minimum Variance": minimum_variance_weights(covariance), "Maximum Sharpe": maximum_sharpe_weights(expected_returns, covariance)}

def run_perturbation_experiment(returns, window = TRADING_DAYS):
    results = []
    for start in range(0, len(returns) - window + 1, window):
        estimation_window = returns.iloc[start:start + window]
        result = perturbation_experiment(estimation_window)
        result["Window Start"] = estimation_window.index[0]
        result["Window End"] = estimation_window.index[-1]
        results.append(result)
    return pd.concat(results, ignore_index = True)


def perturbation_experiment(returns):
    expected_returns = estimate_expected_returns(returns)
    covariance = returns.cov() * TRADING_DAYS
    baseline = optimize_portfolios(expected_returns, covariance)
    records = []

    for ticker in returns.columns:
        for sign in [-1, 1]:
            perturbed_returns = expected_returns.copy()
            perturbed_returns.loc[ticker] += sign * 0.01
            perturbed_covariance = covariance.copy()
            
            scenarios = [("Expected Return", sign * 0.01, perturbed_returns, covariance)]

            scales = pd.Series(1.0, index = returns.columns)

            scales.loc[ticker] += sign * 0.05

            perturbed_covariance = (covariance.mul(scales, axis = 0).mul(scales, axis = 1))

            scenarios.append(("Volatility", sign * 0.05, expected_returns, perturbed_covariance))

            for parameter, shock, mu, sigma in scenarios:
                portfolios = optimize_portfolios(mu, sigma)
                for strategy, weights in portfolios.items():
                    change = calculate_turnover(baseline[strategy], weights)
                    records.append({
                        "Strategy": strategy,
                        "Asset": ticker,
                        "Parameter": parameter,
                        "Shock": shock,
                        "Allocation Change": change
                    })

    return pd.DataFrame(records)

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")
    results = run_perturbation_experiment(returns)
    summary = results.groupby(["Strategy", "Parameter"])["Allocation Change"].agg(["mean", "max"])
    window_summary = results.groupby(["Window Start", "Strategy", "Parameter"])["Allocation Change"].agg(["mean", "max"])

    print("\nSensitivity by estimation window:")
    print((window_summary * 100).round(4).to_string())

    print("\nOptimization sensitivity:")
    print((summary * 100).round(4).to_string())

    print("\nLargest allocation changes:")
    print(results.sort_values("Allocation Change", ascending = False).head(10).round(4).to_string(index = False))

    Path("results").mkdir(exist_ok = True)

    results.to_csv("results/optimization_sensitivity.csv", index = False)