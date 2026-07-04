from data.exchange_manager import get_binance


def get_client():
    return get_binance()


def get_price(symbol="BTC/USDT"):
    client = get_client()
    ticker = client.fetch_ticker(symbol)
    return ticker["last"]