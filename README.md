# Quantitative Research and Portfolio Analytics

A modular quantitative finance research framework integrating Python, C++17 and SQLite to investigate portfolio construction, strategy performance, financial risk and numerical asset valuation.

[Read the full technical report](docs/Research_Report.pdf)

## Research

The project investigates the effects of transaction costs, rebalancing frequency and parameter estimation uncertainty on portfolio strategies, alongside numerical methods for fixed-income and derivatives pricing.

## Key Findings

- Maximum-Sharpe allocation sensitivity varied considerably across five estimation windows, with mean allocation changes under expected-return perturbations ranging from 0% to 8.83%.
- A one-percentage-point reduction in IEF's estimated annual return produced a 45.48% portfolio reallocation in the initial estimation window.
- Increasing transaction costs from 0 to 25 basis points reduced daily momentum's annualized return by 6.82 percentage points.
- Minimum-variance optimization reduced annualized volatility by approximately 65% relative to SPY.
- Monte Carlo standard errors exhibited convergence consistent with the theoretical O(N^(-1/2)) rate.
- C++ Monte Carlo pricing required constant additional memory, while vectorized NumPy achieved faster execution at larger tested simulation counts.

## Interest-Rate Stress Testing

![Bond price sensitivity to interest-rate shocks](results/bond_stress.png)

## Features

### Portfolio Research
- Historical market data ingestion and SQLite storage
- Return, volatility, Sharpe ratio and drawdown analytics
- Covariance and correlation analysis
- Long-only minimum-variance and maximum-Sharpe optimization
- Momentum strategy construction
- Chronological backtesting with transaction costs
- Rebalancing and parameter sensitivity analysis

### Financial Valuation
- Fixed-rate bond pricing and yield-to-maturity estimation
- Duration, convexity and interest-rate stress testing
- European Black-Scholes option pricing
- Analytical option Greeks
- Monte Carlo pricing and confidence intervals
- Python-C++ integration through ctypes

## Architecture

| Component | Technology |
|---|---|
| Data ingestion and storage | yfinance, SQLite |
| Statistical analysis | Python, NumPy, pandas |
| Portfolio optimization | SciPy |
| Visualization | Matplotlib |
| Numerical valuation | C++17 |
| Native interface | ctypes |
| Testing | pytest, C++ unit tests |

## Repository Structure

```text
quant-research-project/
├── cpp/
│   ├── include/
│   ├── src/
│   └── tests/
├── data/
├── results/
├── src/
│   ├── data/
│   ├── research/
│   ├── portfolio/
│   ├── backtesting/
│   └── pricing/
├── tests/
├── docs/
├── requirements.txt
├── .gitignore
├── Makefile
└── README.md
```

## Installation

The project was developed on macOS using Python 3.14.6 on macOS with Apple Clang and a C++17-compatible compiler.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make library
```

## Running the Experiments

Download and initialize historical market data:

```bash
python -m src.data.ingest
```

Run the portfolio and valuation experiments:

```bash
python -m src.research.experiment
python -m src.research.sensitivity
python -m src.research.optimization_sensitivity
python -m src.research.stress
python -m src.research.performance
```

## Testing

```bash
make test
make library
python -m pytest -v
```

## Limitations

The project is intended for educational research. Historical results are sample-dependent, and valuation models and execution assumptions drastically simplify real-world financial markets.

## Acknowledgment

OpenAI's ChatGPT assisted with project development, code implementation, mathematical explanations and report preparation.