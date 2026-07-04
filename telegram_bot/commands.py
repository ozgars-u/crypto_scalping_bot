import requests

from config.settings import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from signals.signal_engine import generate_signal
from scanner.scanner import scan_all_coins, get_top_signals, get_watchlist
from analysis.market_context import analyze_market_context
from telegram_bot.bot import (
    send_signal,
    send_message,
    send_analysis_report,
    send_stats,
    send_watchlist,
    send_market_context,
)
from database.db import get_performance_stats


LAST_UPDATE_ID = None


def get_updates():
    global LAST_UPDATE_ID

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"

    params = {"timeout": 5}

    if LAST_UPDATE_ID is not None:
        params["offset"] = LAST_UPDATE_ID + 1

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if not data.get("ok"):
            print("Telegram getUpdates ok değil:", data)
            return []

        return data.get("result", [])

    except Exception as e:
        print(f"Telegram update alınamadı: {e}")
        return []


def normalize_symbol(text):
    text = text.upper().replace("/", "").replace("USDT", "")
    return f"{text}/USDT"


def send_help():
    send_message(
        "🤖 <b>Crypto Scalping Bot aktif</b>\n\n"
        "<b>Komutlar:</b>\n"
        "/analyze BTC\n"
        "/scan\n"
        "/top5\n"
        "/watch\n"
        "/market\n"
        "/stats\n"
        "/status\n"
        "/help"
    )


def handle_command(text):
    text = text.strip()

    if not text:
        return

    command = text.split()[0].lower()

    if command in ["/start", "/help"]:
        send_help()

    elif command == "/status":
        send_message("✅ <b>Bot aktif ve çalışıyor.</b>")

    elif command == "/stats":
        stats = get_performance_stats()
        send_stats(stats)

    elif command == "/watch":
        send_message("👀 <b>Watch list hazırlanıyor...</b>")
        watch_items = get_watchlist(limit=10)
        send_watchlist(watch_items)

    elif command == "/market":
        market = analyze_market_context(
            symbol="BTC/USDT",
            direction="LONG"
        )
        send_market_context(market)

    elif command == "/analyze":
        parts = text.split()

        if len(parts) < 2:
            send_message("Örnek kullanım: <b>/analyze BTC</b>")
            return

        symbol = normalize_symbol(parts[1])

        send_message(f"🔍 <b>{symbol} analiz ediliyor...</b>")

        signal = generate_signal(symbol)
        send_analysis_report(signal)

    elif command == "/scan":
        send_message("📊 <b>Coin taraması başlatıldı...</b>")
        scan_all_coins(send_to_telegram=True, save_to_db=True)

    elif command == "/top5":
        send_message("🏆 <b>Top 5 sinyal aranıyor...</b>")

        top_signals = get_top_signals(limit=5)

        if not top_signals:
            send_message("Şu an güçlü sinyal bulunamadı.")
            return

        for signal in top_signals:
            send_signal(signal)

    else:
        send_message(
            "Bilinmeyen komut.\n\n"
            "<b>Komutlar:</b>\n"
            "/analyze BTC\n"
            "/scan\n"
            "/top5\n"
            "/watch\n"
            "/market\n"
            "/stats\n"
            "/status\n"
            "/help"
        )


def process_telegram_commands():
    global LAST_UPDATE_ID

    print("Telegram kontrol ediliyor...")

    updates = get_updates()

    print("Updates:", updates)

    for update in updates:
        LAST_UPDATE_ID = update["update_id"]

        message = update.get("message", {})
        chat_id = str(message.get("chat", {}).get("id"))

        print("Gelen chat_id:", chat_id)
        print("Beklenen chat_id:", str(TELEGRAM_CHAT_ID))

        if chat_id != str(TELEGRAM_CHAT_ID):
            print("Chat ID eşleşmedi, atlandı.")
            continue

        text = message.get("text", "")

        if text:
            print(f"Telegram komutu: {text}")
            handle_command(text)