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


def get_bitcoin_price():
    """گرفتن قیمت بیت‌کوین از CoinGecko"""
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    r = requests.get(url)
    data = r.json()
    return data["bitcoin"]["usd"]


def save_to_csv(data_list):
    """ذخیره داده‌ها داخل فایل CSV"""
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Time", "Price"])
        writer.writerows(data_list)


def price_collector():

    global prices
    while True:
        try:
            price = get_bitcoin_price()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            prices.append([now, price])
            print(f"{now} - BTC: {price} USD")

  
            if len(prices) >= 30:
                save_to_csv(prices)
                prices = []
                print("✅ Saved 30 minutes data to CSV and cleared list.")

        except Exception as e:
            print("Error:", e)
        print(f"start {datetime.now().strftime('%M:%S')}")
        time.sleep(60)
        print(f"end {datetime.now().strftime('%M:%S')}")



@app.route("/")
def home():
    return render_template("chart.html")


@app.route("/data")
def data():
    """ارسال داده‌ها برای نمودار"""
    return jsonify(prices)


def start_background_thread():
    t = threading.Thread(target=price_collector, daemon=True)
    t.start()


if __name__ == "__main__":
    start_background_thread()
    app.run(host="0.0.0.0", port=8000, debug=True)
