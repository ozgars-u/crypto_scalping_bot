from dotenv import load_dotenv
import os

load_dotenv()

# Binance API
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY")
BINANCE_SECRET_KEY = os.getenv("BINANCE_SECRET_KEY")

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Timeframes
TIMEFRAMES = ["1m", "5m", "15m"]

# Coin listesi
COINS = [
    "BTC/USDT",
    "ETH/USDT",
    "SOL/USDT",
    "XRP/USDT",
    "BNB/USDT",
    "DOGE/USDT",
    "SUI/USDT",
    "LINK/USDT",
    "AVAX/USDT",
    "ADA/USDT",
    "TRX/USDT",
    "APT/USDT",
    "ARB/USDT",
    "OP/USDT",
    "SEI/USDT",
    "INJ/USDT",
    "FET/USDT",
    "ATOM/USDT",
    "WIF/USDT",
]
# Signal thresholds

SEND_WATCH_SIGNALS = True
MIN_WATCH_SCORE = 55
MIN_SIGNAL_SCORE = 70
DEBUG_MODE = False