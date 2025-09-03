from flask import Flask
import requests
import threading
import time
from collections import deque
import os

# Telegram config
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")  # put your bot token
CHAT_ID = os.getenv("CHAT_ID")  # put your chat id

# Store last 5 minutes of BTC prices
prices = deque(maxlen=5)

app = Flask(__name__)

def get_bitcoin_price():
    """Fetch BTC price from CoinGecko"""
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    r = requests.get(url)
    data = r.json()
    return data["bitcoin"]["usd"]

def send_telegram_message(message: str):
    """Send a message to Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, data=payload)

def price_checker():
    """Check BTC price every 1 min and notify if 3%+ increase in 5 min"""
    while True:
        try:
            time.sleep(60)
            print(time.time())
            price = get_bitcoin_price()
            prices.append((time.time(), price))
            print(f"BTC Price: {price} USD")

            if len(prices) == 2:  # we have 5 minutes of data
                old_price = prices[0][1]
                new_price = prices[-1][1]
                change = ((new_price - old_price) / old_price) * 100
                send_telegram_message(
                        f"🚀 Bitcoin price increased {change:.2f}% in 2 min!\nNow: ${new_price}"
                    )
                
                if change >= 3:
                    send_telegram_message(
                        f"🚀 Bitcoin price increased {change:.2f}% in 5 min!\nNow: ${new_price}"
                    )
        except Exception as e:
            print("Error:", e)

  # wait 1 min

@app.route("/")
def home():
    return {"message": "BTC Price Monitor is running..."}

# Start background thread when Flask app starts
def start_background_thread():
    t = threading.Thread(target=price_checker, daemon=True)
    t.start()

if __name__ == "__main__":
    start_background_thread()
    app.run(host="0.0.0.0", port=8000, debug=True)
