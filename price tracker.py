# main.py
import requests
import psycopg2
import time
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# --- Database connection ---
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

# --- Fetch prices from CoinGecko (free, no API key needed) ---
def fetch_prices():
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": "bitcoin,ethereum",
        "vs_currencies": "usd",
        "include_market_cap": "true",
        "include_24hr_vol": "true"
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()

# --- Insert price into database ---
def save_price(conn, coin, price, market_cap, volume):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO crypto_prices (coin, price_usd, market_cap, volume_24h)
            VALUES (%s, %s, %s, %s)
        """, (coin, price, market_cap, volume))
    conn.commit()

# --- Main pipeline ---
def run():
    print(f"[{datetime.now()}] Fetching crypto prices...")
    
    data = fetch_prices()
    conn = get_connection()

    coins = {
        "bitcoin": data["bitcoin"],
        "ethereum": data["ethereum"]
    }

    for coin, values in coins.items():
        price = values["usd"]
        market_cap = values["usd_market_cap"]
        volume = values["usd_24h_vol"]
        
        save_price(conn, coin, price, market_cap, volume)
        print(f"  {coin.upper()}: ${price:,.2f} saved to DB")

    conn.close()
    print("Done.\n")

# --- Run every hour ---
if __name__ == "__main__":
    while True:
        run()
        print("Waiting 1 hour...\n")
        time.sleep(3600)