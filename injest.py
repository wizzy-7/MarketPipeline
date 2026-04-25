import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine, text

engine = create_engine('sqlite:///market_data.db')

def injest(symbol: str):
    # Import stock data
    ticker = yf.Ticker("AAPL")
    df = ticker.history(start='2024-01-01', end='2026-01-01')

    df.index.name = 'Date'  # naming the index turns it into a colums
    df['symbol'] = symbol   # adding a symbol column to 'tag' each row
    df.reset_index()        # move the Date into a column

    df.to_sql('price_data', con=engine, if_exists='append' index=False)

    print(f"Inserted {len(df)} rows for {symbol}")

if __name__ == "__main__":
    injest("AAPL")








