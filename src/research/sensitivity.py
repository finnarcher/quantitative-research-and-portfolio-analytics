from pathlib import Path

import pandas as pd

from src.data.ingest import TICKERS
from src.research.risk import load_returns_matrix
from src.research.experiment import run_experiment
from src.research.benchmark import compare_strategies
from src.research.metrics import TRADING_DAYS


def run_sensitivity(returns):
    frequencies = ["daily", "monthly", "quarterly", "annual"]
    cost_rates = [0.0, 0.001, 0.0025]

    scenarios = [(f"{frequency} - {cost * 10000:g} bps", frequency, cost) for frequency in frequencies for cost in cost_rates]

    performance_results = []
    turnover_results = []

    for name, frequency, cost in scenarios:
        print(f"Running scenario: {name}")
        strategies, backtests = run_experiment(returns, rebalance = frequency, transaction_cost_rate = cost)
        performance = compare_strategies(strategies)

        performance["Scenario"] = name
        performance["Rebalancing"] = frequency
        performance["Cost (bps)"] = cost * 10000
        performance_results.append(performance)
        
        for strategy, result in backtests.items():
            years = len(result) / TRADING_DAYS
            turnover_results.append({"Scenario": name, "Strategy": strategy, "Annualized Turnover": result["turnover"].sum() / years, "Total Turnover": result["turnover"].sum()})
    
    return (pd.concat(performance_results), pd.DataFrame(turnover_results))

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")
    performance, turnover = run_sensitivity(returns)

    print("\nPerformance sensitivity:")
    print(performance.round(4).to_string())

    print("\nTurnover sensitivity:")
    print(turnover.round(4).to_string(index = False))

    Path("results").mkdir(exist_ok = True)
    performance.to_csv("results/performance_sensitivity.csv", index_label = "Strategy")
    turnover.to_csv("results/turnover_sensitivity.csv", index = False)