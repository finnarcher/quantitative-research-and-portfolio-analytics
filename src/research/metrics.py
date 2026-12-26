import numpy as np

from src.data.database import load_market_data
from src.research.returns import calculate_returns

TRADING_DAYS = 252

def annualized_return(returns):
    returns = returns.dropna()
    cumulative_growth = (1+returns).prod()
    return cumulative_growth ** (TRADING_DAYS / len(returns)) - 1

def annualized_volatility(returns):
    returns = returns.dropna()
    return returns.std() * np.sqrt(TRADING_DAYS)

def sharpe_ratio(returns, risk_free_rate = 0.03):
    returns = returns.dropna()
    daily_rf = (1 + risk_free_rate) ** (1 / TRADING_DAYS) - 1
    excess_returns = returns - daily_rf
    volatility = excess_returns.std()
    if volatility == 0:
        return np.nan
    return np.sqrt(TRADING_DAYS) * (excess_returns.mean() / volatility)

def maximum_drawdown(returns):
    returns = returns.dropna()
    portfolio_value = (1 + returns).cumprod()
    running_peak = portfolio_value.cummax().clip(lower = 1.0)
    drawdown = portfolio_value / running_peak - 1
    return drawdown.min()


if __name__ == "__main__":
    data = load_market_data("SPY", "2019-01-01", "2025-01-01")

    data = calculate_returns(data)
    returns = data["simple_return"]

    print(f"Sharpe ratio: {sharpe_ratio(returns):.2f}")
    print(f"Maximum drawdown: {maximum_drawdown(returns):.2%}")

    print(f"Annualized return: {annualized_return(returns):.2%}")
    print(f"Annualized volatility: {annualized_volatility(returns):.2%}")