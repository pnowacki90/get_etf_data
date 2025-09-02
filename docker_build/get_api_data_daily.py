import psycopg2
from config import load_config
import requests
import sys
import logging
from datetime import date
from datetime import timedelta

logger = logging.getLogger(__name__)
logging.basicConfig(filename='/usr/local/files/etf_api.log', level=logging.INFO, format='%(asctime)s %(levelname)-8s %(message)s')

def get_historical_data(etf_ticker, yesterday):
    api_token = ""
    url = f"https://eodhd.com/api/eod/{etf_ticker}"
    logger.info("Fetching data from EODHD API for %s.", etf_ticker)
    data = requests.get(url, params={"from": yesterday, "to": yesterday, "period": "d", "api_token": api_token, "fmt": "json"}).json()
    if (len(data) == 0):
        print("Yesterdays data for " + etf_ticker + " was empty. Exiting...")
        logger.warning("Yesterdays data is missing from EODHD API. Exiting...")
        sys.exit(0)
    else:
        print("Fetched yesterdays data for", etf_ticker)
        logger.info("%s yesterdays data fetched successfully.", etf_ticker)
        print(data)
        return data[0]

def insert_historical_data(etf_ticker, historical_data):
    sql = "INSERT INTO beta (ticker, day, open_price, high_price, low_price, close_price) VALUES (%s, %s, %s, %s, %s, %s)"
    logger.info("Loading DB connection config.")
    config = load_config()
    try:
        with  psycopg2.connect(**config) as conn:
            with  conn.cursor() as cur:
                # execute the INSERT statement
                cur.execute(sql, (etf_ticker, historical_data['date'], historical_data['open'], historical_data['high'], historical_data['low'], historical_data['close']))

            # commit the changes to the database
            conn.commit()
            print("Database loaded with yesterdays data for", etf_ticker)
            logger.info("Database loaded with %s data.", etf_ticker)
    except (Exception, psycopg2.DatabaseError) as error:
        logger.error(error)
        print(error)

if __name__ == '__main__':
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    with open('/usr/local/files/tickers.txt', 'r') as file:
        tickers = [line.strip() for line in file]
    logger.info("Loaded tickers list.")
    for ticker in tickers:
        historical_data = get_historical_data(ticker, yesterday)
        insert_historical_data(ticker, historical_data)
