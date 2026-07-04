import ta


def calculate_atr(df, period=14):
    atr = ta.volatility.average_true_range(
        df["high"], df["low"], df["close"], window=period
    )
    return atr.iloc[-1]


def check_atr_gate(df, min_atr_pct=0.05, max_atr_pct=3.0):
    atr = calculate_atr(df)
    last_price = df.iloc[-1]["close"]
    atr_pct = (atr / last_price) * 100

    if atr_pct < min_atr_pct:
        return False, f"ATR çok düşük ({atr_pct:.3f}%), piyasa durgun"

    if atr_pct > max_atr_pct:
        return False, f"ATR çok yüksek ({atr_pct:.3f}%), aşırı volatil"

    return True, f"ATR OK ({atr_pct:.3f}%)"


def find_swing_low(df, lookback=20):
    recent = df.tail(lookback)
    return recent["low"].min()


def find_swing_high(df, lookback=20):
    recent = df.tail(lookback)
    return recent["high"].max()


def calculate_hybrid_stop(df, direction, atr_multiplier=1.5, lookback=20):
    entry = df.iloc[-1]["close"]
    atr = calculate_atr(df)
    atr_distance = atr * atr_multiplier

    if direction == "LONG":
        atr_stop = entry - atr_distance
        swing_stop = find_swing_low(df, lookback)
        stop_loss = min(atr_stop, swing_stop)
        stop_type = "Hybrid LONG: ATR + Swing Low"

    elif direction == "SHORT":
        atr_stop = entry + atr_distance
        swing_stop = find_swing_high(df, lookback)
        stop_loss = max(atr_stop, swing_stop)
        stop_type = "Hybrid SHORT: ATR + Swing High"

    else:
        return None

    risk = abs(entry - stop_loss)

    return {
        "entry": entry,
        "stop_loss": stop_loss,
        "risk": risk,
        "atr": atr,
        "atr_stop": atr_stop,
        "swing_stop": swing_stop,
        "stop_type": stop_type
    }


def calculate_entry_sl_tp(df, direction, rr_tp1=2.0, rr_tp2=3.5, rr_tp3=5.0):
    stop_data = calculate_hybrid_stop(df, direction)

    if stop_data is None:
        return None

    entry = stop_data["entry"]
    stop_loss = stop_data["stop_loss"]
    risk = stop_data["risk"]

    if risk <= 0:
        return None

    if direction == "LONG":
        take_profit_1 = entry + (risk * rr_tp1)
        take_profit_2 = entry + (risk * rr_tp2)
        take_profit_3 = entry + (risk * rr_tp3)

    else:
        take_profit_1 = entry - (risk * rr_tp1)
        take_profit_2 = entry - (risk * rr_tp2)
        take_profit_3 = entry - (risk * rr_tp3)

    return {
        "entry": round(entry, 6),
        "stop_loss": round(stop_loss, 6),
        "take_profit_1": round(take_profit_1, 6),
        "take_profit_2": round(take_profit_2, 6),
        "take_profit_3": round(take_profit_3, 6),
        "risk": round(risk, 6),
        "risk_reward": rr_tp1,
        "atr": round(stop_data["atr"], 6),
        "atr_stop": round(stop_data["atr_stop"], 6),
        "swing_stop": round(stop_data["swing_stop"], 6),
        "stop_type": stop_data["stop_type"]
    }


def check_minimum_rr(risk_reward, minimum=2.0):
    return risk_reward >= minimum


def determine_grade(final_score):
    if final_score >= 85:
        return "A+"
    if final_score >= 78:
        return "A"
    if final_score >= 70:
        return "B"
    if final_score >= 60:
        return "WATCH"
    return "NO_TRADE"


def determine_leverage(final_score):
    if final_score >= 85:
        return 5
    if final_score >= 78:
        return 4
    if final_score >= 70:
        return 3
    return 0


def calculate_position_size(account_balance, risk_percent, entry, stop_loss):
    max_loss = account_balance * (risk_percent / 100)
    risk_per_unit = abs(entry - stop_loss)

    if risk_per_unit <= 0:
        return None

    position_size_units = max_loss / risk_per_unit
    position_size_usdt = position_size_units * entry

    return {
        "account_balance": account_balance,
        "risk_percent": risk_percent,
        "max_loss": round(max_loss, 2),
        "position_size_units": round(position_size_units, 6),
        "position_size_usdt": round(position_size_usdt, 2)
    }


def classify_trade_risk(df, direction):
    atr = calculate_atr(df)
    price = df.iloc[-1]["close"]
    atr_pct = (atr / price) * 100

    if atr_pct < 0.15:
        return "LOW"

    if atr_pct < 0.50:
        return "MEDIUM"

    return "HIGH"