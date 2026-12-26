import time
from pathlib import Path
from statistics import median

import numpy as np
import pandas as pd

from src.pricing.native import monte_carlo, option_analytics


def numpy_monte_carlo(spot, strike, rate, volatility, maturity, simulations, seed = 42):
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(simulations)

    terminal_prices = spot * np.exp((rate - 0.5 * volatility**2) * maturity + volatility * np.sqrt(maturity) * z)
    payoffs = np.maximum(terminal_prices - strike, 0)
    discounted = np.exp(-rate * maturity) * payoffs

    price = discounted.mean()

    standard_error = (discounted.std(ddof=1) / np.sqrt(simulations))

    return price, standard_error

def measure_runtime(function, repeats = 5):
    function()
    timings = []

    for _ in range(repeats):
        start = time.perf_counter()
        result = function()
        elapsed = time.perf_counter() - start
        timings.append(elapsed)

    return result, median(timings)

if __name__ == "__main__":
    spot = 100.0
    strike = 100.0
    rate = 0.05
    volatility = 0.20
    maturity = 1.0

    analytical = option_analytics(spot, strike, rate, volatility, maturity).price
    records = []

    for n in [1000, 10000, 100000, 1000000]:
        cpp_result, cpp_time = measure_runtime(lambda: monte_carlo(spot, strike, rate, volatility, maturity, 0, n, 42))
        numpy_result, numpy_time = measure_runtime(lambda: numpy_monte_carlo(spot, strike, rate, volatility, maturity, n))

        records.append({
            "simulations": n,
            "cpp_price": cpp_result.price,
            "numpy_price": numpy_result[0],
            "cpp_se": cpp_result.standard_error,
            "numpy_se": numpy_result[1],
            "cpp_error": abs(cpp_result.price - analytical),
            "numpy_error": abs(numpy_result[0] - analytical),
            "cpp_ms": cpp_time * 1000,
            "numpy_ms": numpy_time * 1000,
            "cpp_speedup": numpy_time / cpp_time
        })

    results = pd.DataFrame(records)

    print(f"Black-Scholes price: {analytical:.6f}")
    print(results.round(6).to_string(index = False))

    Path("results").mkdir(exist_ok = True)

    results.to_csv("results/monte_carlo_benchmark.csv", index = False)