import requests
import time
import os 
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine
from apscheduler.schedulers.blocking import BlockingScheduler


def extract(base_url, symbols: list) -> list:

    # extracts crypto data from binance
    print("Extracting crypto data...")
    prices = []

    for symbol in symbols:
        try:
            response = requests.get(f"{base_url}/avgPrice?symbol={symbol}")
            data = response.json()

            if not "price" in data:
                print(f"Error processing {symbol} data: {data}")
                continue

            symbol_data = {"symbol": symbol, **response.json()}
            prices.append(symbol_data)
        

        except Exception as e:
            print(e)

    return prices



def transform(prices: list):
    if not prices:
        return "No data"

    print("Transforming data ...")
    df = pd.DataFrame(prices)
    df.columns = df.columns.str.lower()  # change column names to lowercase
    df["price"] = df["price"].astype(float)  # change price to float(from string)
    df["price"] = df["price"].round(2)  # round prices to 2dp
    df["closetime"] = pd.to_datetime(
        df["closetime"], unit="ms"
    )  # convert closetime(ms) to datetime
    print("Transformation complete")
    return df



def load_to_staging(df: pd.DataFrame, connection_str: str):
    try:
        print("Loading crypto data to db...")
        engine = create_engine(connection_str)
        df.to_sql(
            "staging", engine, index=False, if_exists="append"
        )  # clears staging every time
        print("Data successfuly loaded to staging")
    except Exception as e:
        print("Error loading crypto data to db...")
        raise


def pipeline(base_url, symbols, connection_str):
    prices = extract(base_url, symbols)
    df = transform(prices)
    load_to_staging(df,connection_str)


if __name__ == "__main__":
    base_url = "https://api.binance.com/api/v3"
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "DOGEUSDT"]
    connection_str = os.getenv("POSTGRES_CONN_URI")
    # connection_str = "postgresql://postgres:postgres@localhost:5432/crypto"

    scheduler = BlockingScheduler()
    scheduler.add_job(lambda:pipeline(base_url, symbols, connection_str), "interval", minutes=2)
    scheduler.start()