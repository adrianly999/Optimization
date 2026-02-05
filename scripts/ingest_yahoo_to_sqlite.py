import os

import sqlite3
from pathlib import Path

import pandas as pd
import yfinance as yf

DB_PATH = Path("data/prices.db")


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS prices (
        ticker TEXT NOT NULL,
        date   TEXT NOT NULL,
        open   REAL,
        high   REAL,
        low    REAL,
        close  REAL,
        adj_close REAL,
        volume REAL,
        PRIMARY KEY (ticker, date)
    );
    """)
    conn.commit()

def upsert_prices(conn: sqlite3.Connection, ticker: str, df: pd.DataFrame) -> int:
    if df.empty:
        return 0

    df = df.rename(columns={
        "Open":"open","High":"high","Low":"low","Close":"close",
        "Adj Close":"adj_close","Volume":"volume"
    }).copy()

    df["ticker"] = ticker
    df["date"] = df.index.strftime("%Y-%m-%d")
    rows = df[["ticker","date","open","high","low","close","adj_close","volume"]].itertuples(index=False, name=None)

    conn.executemany("""
        INSERT INTO prices (ticker, date, open, high, low, close, adj_close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(ticker, date) DO UPDATE SET
            open=excluded.open,
            high=excluded.high,
            low=excluded.low,
            close=excluded.close,
            adj_close=excluded.adj_close,
            volume=excluded.volume;
    """, list(rows))
    conn.commit()
    return len(df)

def main():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    tickers = ["AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOG", "GOOGL", "AVGO", "TSLA", "NFLX",
    "COST", "WMT", "JPM", "V", "MA", "ORCL", "LLY", "XOM", "JNJ", "BRK-B", "UNH", "HD", "AXP",
    "KO", "PG", "IBM", "MCD", "CVX", "CAT", "GS", "HON", "MRK", "CSCO", "ASML", "CMCSA", "PEP",
    "QCOM", "TXN", "ADBE", "AMGN", "SBUX", "SHY", "IEF", "TLT", "LQD", "HYG", "TIP", "BND", "EMB",
    "SPY", "QQQ", "DIA", "IWM", "GLD", "SLV", "VNQ", "DBC", "XLK", "XLF", "XLE", "XLV", "XLY",
    "XLP", "XLI", "XLU", "MTUM", "VLUE", "QUAL", "USMV", "SIZE", "EWJ", "MCHI", "EWY", "EWT",
    "INDA", "AIA", "BNDX", "EMB", "ELD", "CBON", "JGB"]

    start = "2015-01-01"

    conn = sqlite3.connect(DB_PATH)
    ensure_schema(conn)

    for t in tickers:
        data = yf.download(t, period="5y", interval="1d", auto_adjust=False, progress=False, threads=False)
        n = upsert_prices(conn, t, data)
        print(f"{t}: saved {n} rows")

    conn.close()
    print(f"DB saved at: {DB_PATH.resolve()}")

if __name__ == "__main__":
    main()
