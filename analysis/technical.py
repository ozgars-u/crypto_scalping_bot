import pandas as pd
import ta


def add_indicators(df):
    df = df.copy()

    df["ema20"] = ta.trend.ema_indicator(df["close"], window=20)
    df["ema50"] = ta.trend.ema_indicator(df["close"], window=50)
    df["ema200"] = ta.trend.ema_indicator(df["close"], window=200)

    df["rsi"] = ta.momentum.rsi(df["close"], window=14)

    macd = ta.trend.MACD(df["close"])
    df["macd"] = macd.macd()
    df["macd_signal"] = macd.macd_signal()
    df["macd_hist"] = macd.macd_diff()

    df["volume_avg20"] = df["volume"].rolling(window=20).mean()

    df["atr"] = ta.volatility.average_true_range(
        high=df["high"],
        low=df["low"],
        close=df["close"],
        window=14
    )

    return df


def atr_filter(df):
    last_atr = df.iloc[-1]["atr"]
    avg_atr = df["atr"].tail(50).mean()

    if pd.isna(last_atr) or pd.isna(avg_atr) or avg_atr == 0:
        return True, "ATR OK"

    if last_atr < avg_atr * 0.5:
        return False, "NO TRADE: ATR çok düşük"

    if last_atr > avg_atr * 3:
        return False, "NO TRADE: ATR çok yüksek"

    return True, "ATR OK"


def score_ema_structure(df):
    last = df.iloc[-1]
    price = last["close"]
    ema20 = last["ema20"]
    ema50 = last["ema50"]
    ema200 = last["ema200"]

    if ema20 > ema50 > ema200 and price > ema20:
        return 10, "LONG"

    if ema20 < ema50 < ema200 and price < ema20:
        return 10, "SHORT"

    if ema20 > ema50 and abs(ema50 - ema200) / ema200 < 0.003:
        return 5, "LONG"

    if ema20 < ema50 and abs(ema50 - ema200) / ema200 < 0.003:
        return 5, "SHORT"

    return 0, "NEUTRAL"


def score_market_structure(df, lookback=15):
    recent = df.tail(lookback)

    highs = recent["high"]
    lows = recent["low"]

    mid = len(recent) // 2

    first_high = highs.iloc[:mid].max()
    second_high = highs.iloc[mid:].max()

    first_low = lows.iloc[:mid].min()
    second_low = lows.iloc[mid:].min()

    if second_high > first_high and second_low > first_low:
        return 5, "LONG"

    if second_high < first_high and second_low < first_low:
        return 5, "SHORT"

    return 0, "NEUTRAL"


def score_rsi(df):
    rsi = df.iloc[-1]["rsi"]

    if pd.isna(rsi):
        return 0, "NEUTRAL"

    if rsi > 80 or rsi < 20:
        return -3, "RISK"

    if 55 <= rsi <= 70:
        return 5, "LONG"

    if 30 <= rsi <= 45:
        return 5, "SHORT"

    return 0, "NEUTRAL"


def score_macd(df):
    last = df.iloc[-1]
    prev = df.iloc[-2]

    bullish_cross = prev["macd"] < prev["macd_signal"] and last["macd"] > last["macd_signal"]
    bearish_cross = prev["macd"] > prev["macd_signal"] and last["macd"] < last["macd_signal"]

    if bullish_cross and last["macd_hist"] > 0:
        return 5, "LONG"

    if bearish_cross and last["macd_hist"] < 0:
        return 5, "SHORT"

    if last["macd"] > last["macd_signal"] and last["macd_hist"] > 0:
        return 3, "LONG"

    if last["macd"] < last["macd_signal"] and last["macd_hist"] < 0:
        return 3, "SHORT"

    return 0, "NEUTRAL"


def score_volume(df):
    last = df.iloc[-1]
    avg_volume = last["volume_avg20"]

    if pd.isna(avg_volume) or avg_volume == 0:
        return 0

    ratio = last["volume"] / avg_volume

    if ratio >= 1.5:
        return 5

    if ratio >= 1.0:
        return 2

    return 0


def analyze_technical(df):
    df = add_indicators(df)

    atr_ok, atr_message = atr_filter(df)

    if not atr_ok:
        return {
            "score": 0,
            "direction": "NO TRADE",
            "reason": atr_message
        }

    ema_score, ema_dir = score_ema_structure(df)
    structure_score, structure_dir = score_market_structure(df)
    rsi_score, rsi_dir = score_rsi(df)
    macd_score, macd_dir = score_macd(df)
    volume_score = score_volume(df)

    total_score = ema_score + structure_score + rsi_score + macd_score + volume_score

    directions = [ema_dir, structure_dir, rsi_dir, macd_dir]
    long_votes = directions.count("LONG")
    short_votes = directions.count("SHORT")

    if long_votes > short_votes:
        direction = "LONG"
    elif short_votes > long_votes:
        direction = "SHORT"
    else:
        direction = "NEUTRAL"

    return {
        "score": total_score,
        "direction": direction,
        "atr": atr_message,
        "breakdown": {
            "ema": ema_score,
            "structure": structure_score,
            "rsi": rsi_score,
            "macd": macd_score,
            "volume": volume_score
        }
    }


def calculate_mtf_bonus(direction_1m, direction_5m, direction_15m):
    directions = [direction_1m, direction_5m, direction_15m]

    long_count = directions.count("LONG")
    short_count = directions.count("SHORT")

    if long_count == 3:
        return 5, "LONG"

    if short_count == 3:
        return 5, "SHORT"

    if long_count == 2:
        return 2, "LONG"

    if short_count == 2:
        return 2, "SHORT"

    return 0, "NEUTRAL"


def analyze_full_technical(symbol, timeframes_data):
    results = {}

    for tf, df in timeframes_data.items():
        results[tf] = analyze_technical(df)

    mtf_bonus, mtf_direction = calculate_mtf_bonus(
        results["1m"]["direction"],
        results["5m"]["direction"],
        results["15m"]["direction"]
    )

    primary = results["5m"]

    final_score = primary["score"] + mtf_bonus

    return {
        "symbol": symbol,
        "final_technical_score": final_score,
        "primary_direction": primary["direction"],
        "mtf_bonus": mtf_bonus,
        "mtf_direction": mtf_direction,
        "timeframes": results
    }