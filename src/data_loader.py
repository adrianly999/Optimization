import sqlite3
import pandas as pd

def load_prices(db_path="data/prices.db"):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql(
        """
        SELECT ticker, date, adj_close
        FROM prices
        ORDER BY date
        """,
        conn,
        parse_dates=["date"]
    )
    conn.close()
    return df
