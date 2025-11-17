import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

API_KEY = 'PFEPVDQDVTSF1A0F'

def get_stock_data(symbol, function='TIME_SERIES_DAILY', start_date=None, end_date=None):
    url = f'https://www.alphavantage.co/query'
    params = {
        'function': function,
        'symbol': symbol,
        'apikey': API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    if 'Time Series (Daily)' not in data:
        print("Error retrieving data. Check symbol or API quota.")
        return None

    time_series = data['Time Series (Daily)']
    df = pd.DataFrame(time_series).T
    df = df.rename(columns={
        '1. open': 'Open', 
        '2. high': 'High', 
        '3. low': 'Low', 
        '4. close': 'Close', 
        '5. volume': 'Volume'
    })

    df.index = pd.to_datetime(df.index)
    df = df.astype({
        'Open': 'float64', 'High': 'float64', 'Low': 'float64',
        'Close': 'float64', 'Volume': 'int64'
    })

    if start_date:
        df = df[df.index >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df.index <= pd.to_datetime(end_date)]
    
    return df

def plot_stock_data(df, stock_symbol):
    plt.figure(figsize=(10,5))
    plt.plot(df.index, df['Close'], label=stock_symbol)
    plt.xlabel('Date')
    plt.ylabel('Closing Price')
    plt.title(f'{stock_symbol} Stock Price')
    plt.grid(True)
    plt.legend()
    plt.show()

if __name__ == '__main__':
    stock_symbol = input("Enter stock symbol (e.g., AAPL): ")
    start_date = input("Enter start date (YYYY-MM-DD): ")
    end_date = input("Enter end date (YYYY-MM-DD): ")

    df = get_stock_data(stock_symbol, start_date=start_date, end_date=end_date)

    if df is not None:
        plot_stock_data(df, stock_symbol)
