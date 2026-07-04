import ccxt

from config.settings import BINANCE_API_KEY, BINANCE_SECRET_KEY
from utils.rate_limiter import binance_limiter, bybit_limiter


_binance = None
_bybit = None


def get_binance():
    global _binance

    binance_limiter.wait()

    if _binance is None:
        _binance = ccxt.binanceusdm({
            "apiKey": BINANCE_API_KEY,
            "secret": BINANCE_SECRET_KEY,
            "enableRateLimit": True,
            "timeout": 20000,
            "options": {
                "defaultType": "future",
                "adjustForTimeDifference": True
            }
        })

        print("✅ Binance bağlantısı oluşturuldu.")

    return _binance


def get_bybit():
    global _bybit

    bybit_limiter.wait()

    if _bybit is None:
        _bybit = ccxt.bybit({
            "enableRateLimit": True,
            "timeout": 20000,
            "options": {
                "defaultType": "swap"
            }
        })

        print("✅ Bybit bağlantısı oluşturuldu.")

    return _bybit