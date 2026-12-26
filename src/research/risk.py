import pandas as pd

from src.data.database import load_market_data
from src.data.ingest import TICKERS
from src.research.metrics import TRADING_DAYS


def load_returns_matrix(tickers, start_date, end_date):
    price_series = []
    
    for ticker in tickers:
        data = load_market_data(ticker, start_date, end_date)
        if data.empty:
            raise ValueError(f"No stored data for {ticker}")
        prices = data.set_index("date")["close"]
        prices = prices.rename(ticker)
        price_series.append(prices)

    prices = pd.concat(price_series, axis = 1).sort_index()
    returns = prices.pct_change(fill_method = None)
    return returns.dropna()

def covariance_matrix(returns):
    return returns.cov() * TRADING_DAYS

def correlation_matrix(returns):
    return returns.corr()

if __name__ == "__main__":
    returns = load_returns_matrix(TICKERS, "2019-01-01", "2025-01-01")

    print("Returns matrix:")
    print(returns.head())

    print("\nAnnualized covariance matrix:")
    print(covariance_matrix(returns).round(4))

    print("\nCorrelation matrix:")
    print(correlation_matrix(returns).round(3))