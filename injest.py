import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine, text
import schedule
import time

engine = create_engine('sqlite:///market_data.db')
SYMBOLS = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM", "V", "UNH"]
with engine.connect() as conn:
    conn.execute(text("DROP TABLE IF EXISTS price_data"))
    conn.execute(text("""
        CREATE TABLE price_data (
            symbol      TEXT NOT NULL, 
            date        TEXT NOT NULL,
            open        REAL,
            high        REAL,
            low         REAL,
            close       REAL,
            volume      INTEGER,
            dividends   REAL,
            stock_splits REAL,
            PRIMARY KEY (symbol, date)
        )
    """))
    conn.commit()

def injest(symbol: str):
    # Import stock data
    ticker = yf.Ticker(symbol)
    df = ticker.history(start='2024-01-01', end='2026-01-01')

    df.index.name = 'date'  # naming the index turns it into a column
    df['symbol'] = symbol   # adding a symbol column to 'tag' each row
    df = df.reset_index()   # move the Date into a column (must reassign!)
    
    with engine.connect() as conn:
        for _, row in df.iterrows():
            conn.execute(text("""
                INSERT OR IGNORE INTO price_data
                (symbol, date, open, high, low, close, volume, dividends, stock_splits)
                VALUES (:symbol, :date, :open, :high, :low, :close, :volume, :dividends, :stock_splits)
            """), {
                'symbol': row['symbol'],
                'date': str(row['date']),
                'open': row['Open'],
                'high': row['High'],
                'low': row['Low'],
                'close': row['Close'],
                'volume': row['Volume'],
                'dividends': row['Dividends'],
                'stock_splits': row['Stock Splits'],
            })
        conn.commit()

    print(f"Inserted {len(df)} rows for {symbol}")

def get_prices(symbol: str) -> pd.DataFrame:
    query = "SELECT * FROM price_data WHERE symbol = :symbol"
    with engine.connect() as conn:  # opens a connection to the database
        df = pd.read_sql(text(query), con=conn, params={'symbol': symbol})
    return df


def run_all():
    for symbol in SYMBOLS:
        injest(symbol)


if __name__ == "__main__":
    schedule.every(1).hour.do(run_all)
    run_all()
    while True:
        schedule.run_pending()
        time.sleep(60)








