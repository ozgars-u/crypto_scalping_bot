from telegram_bot.commands import process_telegram_commands
import time
import schedule

from database.db import init_db
from telegram_bot.bot import send_message
from scanner.scanner import scan_all_coins
from analysis.performance_tracker import track_open_signals


def check_performance():
    print("\nAçık sinyaller kontrol ediliyor...")
    closed_results = track_open_signals()

    for result in closed_results:
        message = (
            f"📌 <b>Signal Closed</b>\n\n"
            f"<b>Coin:</b> {result['symbol']}\n"
            f"<b>Outcome:</b> {result['outcome']}\n"
            f"<b>Exit Price:</b> {result['exit_price']}\n"
            f"<b>PnL:</b> {result['pnl_percent']}%"
        )
        send_message(message)


def main():
    print("🚀 Crypto Scalping Signal Bot başlatılıyor...")

    init_db()

    send_message(
        "🤖 <b>Crypto Scalping Signal Bot Started</b>\n\n"
        "✅ Database aktif\n"
        "✅ Scanner aktif\n"
        "✅ Performance tracker aktif\n\n"
        "Bot her 5 dakikada coinleri tarayacak."
    )

    scan_all_coins()

    schedule.every(5).minutes.do(scan_all_coins)
    schedule.every(1).minutes.do(check_performance)

    print("Bot çalışıyor. Durdurmak için Ctrl + C.")

    while True:
        schedule.run_pending()
        process_telegram_commands()
        time.sleep(5)


if __name__ == "__main__":
    main()