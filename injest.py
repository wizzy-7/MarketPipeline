import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine, text

engine = create_engine('sqlite:///market_data.db')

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
    ticker = yf.Ticker("AAPL")
    df = ticker.history(start='2024-01-01', end='2026-01-01')

    df.index.name = 'Date'  # naming the index turns it into a column
    df['symbol'] = symbol   # adding a symbol column to 'tag' each row
    df = df.reset_index()   # move the Date into a column (must reassign!)
    
    # rename columns to match database schema (lowercase)
    df.columns = [c.lower().replace(' ', '_') for c in df.columns]

    # convert the data frame to a sql table
    df.to_sql('price_data', con=engine, if_exists='append', index=False)

    print(f"Inserted {len(df)} rows for {symbol}")

def get_prices(symbol: str) -> pd.DataFrame:
    query = "SELECT * FROM price_data WHERE symbol = :symbol"
    with engine.connect() as conn:  # opens a connection to the database
        df = pd.read_sql(text(query), con=conn, params={'symbol': symbol})
    return df

if __name__ == "__main__":

    injest("AAPL")
    print(get_prices("AAPL"))








