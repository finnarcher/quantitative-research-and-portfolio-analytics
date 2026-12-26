import pandas as pd


def rebalance_period(date, frequency):
    frequencies = {"daily": "D", "monthly": "M", "quarterly": "Q", "annual": "Y"}
    if frequency is None:
        return None
    if frequency not in frequencies:
        raise ValueError("Invalid rebalancing frequency")
    return pd.Timestamp(date).to_period(frequencies[frequency])