from flask import Flask, render_template, request
import pandas as pd
import matplotlib.pyplot as plt
import requests
import io
import base64
import os

app = Flask(__name__)

API_KEY = "PFEPVDQDVTSF1A0F"

def load_stock_symbols():
    df = pd.read_csv("stocks.csv")
    return df["Symbol"].tolist()

def get_stock_data(symbol):
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "apikey": API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    if "Time Series (Daily)" not in data:
        return None

    ts = data["Time Series (Daily)"]
    df = pd.DataFrame(ts).T
    df = df.rename(columns={
        "1. open": "Open",
        "2. high": "High",
        "3. low": "Low",
        "4. close": "Close",
        "5. volume": "Volume"
    })

    df.index = pd.to_datetime(df.index)
    df = df.astype(float)

    return df

def create_chart(df, symbol):
    plt.figure(figsize=(10, 5))
    plt.plot(df.index, df["Close"], label="Closing Price")
    plt.title(f"{symbol} Stock Price")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.grid(True)
    plt.legend()

    img = io.BytesIO()
    plt.savefig(img, format="png")
    img.seek(0)

    return base64.b64encode(img.getvalue()).decode("utf-8")


@app.route("/", methods=["GET", "POST"])
def index():
    symbols = load_stock_symbols()
    chart = None
    error = None

    if request.method == "POST":
        symbol = request.form.get("symbol")
        df = get_stock_data(symbol)

        if df is None:
            error = "Error retrieving data. API limit or invalid stock symbol."
        else:
            chart = create_chart(df, symbol)

    return render_template("index.html", symbols=symbols, chart=chart, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
