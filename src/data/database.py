import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("data/market_data.db")

def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connected:
        connected.execute(
            """CREATE TABLE IF NOT EXISTS market_prices(
                ticker TEXT NOT NULL,
                date TEXT NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume INTEGER NOT NULL,
                PRIMARY KEY (ticker, date)          
            )""")


def insert_market_data(data):
    data = data.copy()
    data["date"] = data["date"].dt.strftime("%Y-%m-%d")
    columns = ["ticker", "date", "open", "high", "low", "close", "volume"]
    rows = list(data[columns].itertuples(index = False, name = None))

    with sqlite3.connect(DB_PATH) as connected:
        connected.executemany(
            """ INSERT OR IGNORE INTO market_prices 
            (ticker, date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)""", rows)

def load_market_data(ticker, start_date, end_date):
    with sqlite3.connect(DB_PATH) as connected:
        data = pd.read_sql_query("""
            SELECT *
            FROM market_prices
            WHERE ticker = ?
                AND date >= ?
                AND date < ?
            ORDER BY date ASC""", connected, params = (ticker, start_date, end_date))
    return data

def database_summary():
    with sqlite3.connect(DB_PATH) as connected:
        return pd.read_sql_query("""
            SELECT
                ticker,
                COUNT(*) AS records,
                MIN(date) AS first_date,
                MAX(date) AS last_date
            FROM market_prices
            GROUP BY ticker
            ORDER BY ticker
        """, connected)

if __name__ == "__main__":
    print(database_summary())