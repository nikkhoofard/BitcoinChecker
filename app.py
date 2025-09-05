from flask import Flask, render_template, jsonify
import requests
import threading
import time
import csv
import os
from datetime import datetime

app = Flask(__name__)


prices = []


DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
CSV_FILE = os.path.join(DATA_DIR, "history.csv")


TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")  
CHAT_ID = os.getenv("CHAT_ID")                

def get_bitcoin_price():

    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    r = requests.get(url)
    data = r.json()
    return data["bitcoin"]["usd"]


def send_telegram_message(message: str):

    if not TELEGRAM_TOKEN or not CHAT_ID:
        print("⚠️ Telegram config not set, skipping message.")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print("Telegram error:", e)


def save_to_csv(data_list):

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Time", "Price"])
        writer.writerows(data_list)


def price_collector():

    global prices
    while True:
        
        try:
            time.sleep(120)
            price = get_bitcoin_price()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            prices.append([now, price])
            print(f"{now} - BTC: {price} USD")

            if len(prices) >= 5:
                old_price = prices[-5][1]  
                new_price = prices[-1][1]  
                change = ((new_price - old_price) / old_price) * 100

                if abs(change) >= 3: 
                    direction = "increased 🚀" if change > 0 else "dropped 📉"
                    send_telegram_message(
                        f"⚡ Bitcoin price {direction} {change:.2f}% in last 5 min!\n"
                        f"Now: ${new_price}"
                    )


            if len(prices) >= 30:
                save_to_csv(prices)
                prices = []
                print("✅ Saved 30 minutes data to CSV and cleared list.")

        except Exception as e:
            print("Error:", e)



@app.route("/")
def home():
    return render_template("chart.html")


@app.route("/data")
def data():

    return jsonify(prices)


def start_background_thread():
    t = threading.Thread(target=price_collector, daemon=True)
    t.start()


if __name__ == "__main__":
    start_background_thread()
    app.run(host="0.0.0.0", port=8000, debug=True)
