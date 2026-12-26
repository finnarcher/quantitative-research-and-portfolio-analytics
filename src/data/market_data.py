import yfinance as yf


def get_market_data(ticker, start_date, end_date):
    data = yf.download(ticker, start = start_date, end = end_date, auto_adjust = True, multi_level_index = False)
    if data.empty:
        raise ValueError(f"Unable to find historical data for {ticker}")
    data = data.reset_index()
    data.columns = data.columns.str.lower()
    data["ticker"] = ticker

    return data


if __name__ == "__main__":
    data = get_market_data("SPY", "2019-01-01", "2025-01-01")
