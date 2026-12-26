from src.data.market_data import get_market_data
from src.data.database import (initialize_database,insert_market_data)

TICKERS = ["SPY", "QQQ", "IWM", "IEF", "TLT", "GLD"]

def ingest_assets(tickers, start_date, end_date):
    initialize_database()
    for ticker in tickers:
        data = get_market_data(ticker, start_date, end_date)
        insert_market_data(data)

if __name__ == "__main__":
    ingest_assets(TICKERS, "2019-01-01", "2025-01-01")