import time

from signals.signal_engine import generate_signal
from database.db import save_signal, has_open_signal
from telegram_bot.bot import send_signal, send_scan_summary
from config.settings import COINS, DEBUG_MODE


def print_debug(symbol, signal):
    if not DEBUG_MODE:
        return

    print("\n" + "=" * 70)
    print(f"📊 DEBUG | {symbol}")

    debug = signal.get("debug_breakdown")

    if debug:
        print(f"Technical   : {debug['technical']['score']:>5} / {debug['technical']['max']}")
        print(f"Smart Money : {debug['smart_money']['score']:>5} / {debug['smart_money']['max']}")
        print(f"News        : {debug['news']['score']:>5} / {debug['news']['max']}")
        print(f"Coin        : {debug['coin']['score']:>5} / {debug['coin']['max']}")

        print("-" * 40)

        print(f"Raw Score   : {debug['total']['raw_score']} / {debug['total']['max_raw_score']}")
        print(f"Final Score : {debug['total']['final_score']} /100")
        print(f"Decision    : {signal.get('decision')}")
        print(f"Grade       : {signal.get('grade')}")
        print(f"Reason      : {signal.get('reason')}")
    else:
        print("Debug breakdown bulunamadı.")

    print("=" * 70)


def scan_all_coins(send_to_telegram=True, save_to_db=True):
    print("\n" + "=" * 60)
    print(f"Coin taraması başlıyor: {len(COINS)} coin")
    print("=" * 60)

    signals = []
    no_trade_count = 0
    duplicate_count = 0
    error_count = 0

    for symbol in COINS:
        try:
            signal = generate_signal(symbol)

            print_debug(symbol, signal)

            if signal.get("decision") == "NO_TRADE":
                no_trade_count += 1
                print(f"⚪ {symbol}: {signal.get('reason')}")
                time.sleep(1)
                continue

            direction = signal.get("decision")

            if has_open_signal(symbol, direction):
                duplicate_count += 1
                print(f"⏳ Duplicate sinyal atlandı: {symbol} {direction}")
                time.sleep(1)
                continue

            if save_to_db:
                signal_id = save_signal(signal)
                signal["db_id"] = signal_id

            signals.append(signal)

            print(
                f"✅ {symbol} | {direction} | "
                f"Grade: {signal.get('grade')} | "
                f"Score: {signal.get('final_score')}"
            )

            if send_to_telegram:
                send_signal(signal)

        except Exception as e:
            error_count += 1
            print(f"❌ Hata ({symbol}): {e}")

        time.sleep(1)

    signals = rank_signals(signals)

    if send_to_telegram:
        send_scan_summary(
            total_coins=len(COINS),
            signals_found=len(signals),
            no_trade_count=no_trade_count,
            error_count=error_count
        )

    print("=" * 60)
    print("Tarama tamamlandı.")
    print(f"Sinyal sayısı: {len(signals)}")
    print(f"No Trade: {no_trade_count}")
    print(f"Duplicate: {duplicate_count}")
    print(f"Hata: {error_count}")
    print("=" * 60)

    return {
        "signals": signals,
        "signals_found": len(signals),
        "no_trade_count": no_trade_count,
        "duplicate_count": duplicate_count,
        "error_count": error_count,
        "total_coins": len(COINS)
    }


def rank_signals(signals):
    return sorted(
        signals,
        key=lambda x: x.get("final_score", 0),
        reverse=True
    )


def get_top_signals(limit=5):
    result = scan_all_coins(
        send_to_telegram=False,
        save_to_db=False
    )

    return result["signals"][:limit]

def get_watchlist(limit=10):
    result = scan_all_coins(
        send_to_telegram=False,
        save_to_db=False
    )

    watch_items = []

    for signal in result["signals"]:
        if signal.get("decision") == "WATCH":
            watch_items.append(signal)

    watch_items = sorted(
        watch_items,
        key=lambda x: x.get("final_score", 0),
        reverse=True
    )

    return watch_items[:limit]