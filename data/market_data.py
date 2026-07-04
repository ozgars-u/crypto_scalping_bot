import pandas as pd
from data.binance_client import get_client

def get_ohlcv(symbol="BTC/USDT", timeframe="5m", limit=200):
    """
    Binance'ten OHLCV (mum) verisi çeker.
    limit=200 -> son 200 mum (göstergeler için yeterli geçmiş)
    """
    client = get_client()
    raw_data = client.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)

    df = pd.DataFrame(
        raw_data,
        columns=["timestamp", "open", "high", "low", "close", "volume"]
    )

    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df.set_index("timestamp", inplace=True)

    return df


def get_multi_timeframe_data(symbol, timeframes):
    """
    Tek bir coin için birden fazla zaman dilimini aynı anda çeker.
    Örnek çıktı:
    {
        "1m": DataFrame,
        "5m": DataFrame,
        "15m": DataFrame
    }
    """
    result = {}
    for tf in timeframes:
        result[tf] = get_ohlcv(symbol=symbol, timeframe=tf, limit=200)
    return result


def get_all_coins_data(coins, timeframes):
    """
    Tüm coinler için tüm zaman dilimi verilerini çeker.
    Örnek çıktı:
    {
        "BTC/USDT": {
            "1m": DataFrame,
            "5m": DataFrame,
            ...
        },
        "ETH/USDT": {
            "1m": DataFrame,
            ...
        }
    }
    """
    all_data = {}
    for coin in coins:
        print(f"Veri çekiliyor: {coin}")
        all_data[coin] = get_multi_timeframe_data(coin, timeframes)
    return all_data