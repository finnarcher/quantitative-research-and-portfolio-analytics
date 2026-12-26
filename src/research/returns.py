import numpy as np

from src.data.database import load_market_data

def calculate_returns(data):
    data = data.copy()
    if data["ticker"].nunique() != 1:
        raise ValueError("Did not receive exactly one asset")
    data = data.sort_values("date")
    data["simple_return"] = data["close"].pct_change(fill_method = None)
    data["log_return"] = np.log1p(data["simple_return"])

    return data

if __name__ == "__main__":
    data = load_market_data("SPY", "2024-01-01", "2024-02-01")
    data = calculate_returns(data)
    print(data[["date", "close", "simple_return", "log_return"]].head(10))