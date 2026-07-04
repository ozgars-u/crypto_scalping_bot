from database.db import get_open_signals, close_signal
from data.binance_client import get_price


def check_signal_outcome(signal, current_price):
    direction = signal["direction"]

    if direction == "LONG":
        if current_price >= signal["take_profit_2"]:
            return "TP2_HIT"
        if current_price >= signal["take_profit_1"]:
            return "TP1_HIT"
        if current_price <= signal["stop_loss"]:
            return "SL_HIT"

    if direction == "SHORT":
        if current_price <= signal["take_profit_2"]:
            return "TP2_HIT"
        if current_price <= signal["take_profit_1"]:
            return "TP1_HIT"
        if current_price >= signal["stop_loss"]:
            return "SL_HIT"

    return None


def calculate_pnl_percent(signal, exit_price):
    entry = signal["entry_price"]
    direction = signal["direction"]

    if not entry:
        return 0

    if direction == "LONG":
        pnl = ((exit_price - entry) / entry) * 100
    else:
        pnl = ((entry - exit_price) / entry) * 100

    return round(pnl, 2)


def track_open_signals():
    open_signals = get_open_signals()

    if not open_signals:
        print("Açık sinyal yok.")
        return []

    closed_results = []

    print(f"{len(open_signals)} açık sinyal kontrol ediliyor...")

    for signal in open_signals:
        try:
            current_price = get_price(signal["symbol"])
            outcome = check_signal_outcome(signal, current_price)

            if outcome:
                pnl = calculate_pnl_percent(signal, current_price)
                close_signal(signal["id"], outcome, current_price, pnl)

                result = {
                    "symbol": signal["symbol"],
                    "outcome": outcome,
                    "exit_price": current_price,
                    "pnl_percent": pnl
                }

                closed_results.append(result)
                print(f"{signal['symbol']} kapandı: {outcome} | PnL: {pnl}%")

        except Exception as e:
            print(f"Hata ({signal['symbol']}): {e}")

    return closed_results