def detect_breakout_pattern(df):
    recent = df.tail(30)

    high_now = recent["high"].iloc[-1]
    close_now = recent["close"].iloc[-1]

    resistance = recent["high"].iloc[:-1].max()
    support = recent["low"].iloc[:-1].min()

    if close_now > resistance:
        return {
            "pattern": "Breakout",
            "direction": "LONG",
            "confidence": 75,
            "reason": "Price closed above recent resistance",
            "activation_price": round(resistance, 6)
        }

    if close_now < support:
        return {
            "pattern": "Breakdown",
            "direction": "SHORT",
            "confidence": 75,
            "reason": "Price closed below recent support",
            "activation_price": round(support, 6)
        }

    return None


def detect_flag_pattern(df):
    recent = df.tail(20)

    first_close = recent["close"].iloc[0]
    last_close = recent["close"].iloc[-1]

    change_pct = ((last_close - first_close) / first_close) * 100

    highs_down = recent["high"].iloc[-1] < recent["high"].iloc[-5]
    lows_up = recent["low"].iloc[-1] > recent["low"].iloc[-5]

    if change_pct > 1 and highs_down:
        return {
            "pattern": "Bull Flag Watch",
            "direction": "LONG",
            "confidence": 65,
            "reason": "Strong move up followed by small pullback",
            "activation_price": round(recent["high"].tail(5).max(), 6)
        }

    if change_pct < -1 and lows_up:
        return {
            "pattern": "Bear Flag Watch",
            "direction": "SHORT",
            "confidence": 65,
            "reason": "Strong move down followed by small bounce",
            "activation_price": round(recent["low"].tail(5).min(), 6)
        }

    return None


def detect_double_top_bottom(df):
    recent = df.tail(40)

    high1 = recent["high"].iloc[:20].max()
    high2 = recent["high"].iloc[20:].max()

    low1 = recent["low"].iloc[:20].min()
    low2 = recent["low"].iloc[20:].min()

    high_diff = abs(high1 - high2) / high1
    low_diff = abs(low1 - low2) / low1

    if high_diff < 0.003:
        return {
            "pattern": "Double Top",
            "direction": "SHORT",
            "confidence": 70,
            "reason": "Price rejected similar resistance twice",
            "activation_price": round(recent["low"].tail(10).min(), 6)
        }

    if low_diff < 0.003:
        return {
            "pattern": "Double Bottom",
            "direction": "LONG",
            "confidence": 70,
            "reason": "Price defended similar support twice",
            "activation_price": round(recent["high"].tail(10).max(), 6)
        }

    return None


def analyze_patterns(df):
    patterns = []

    for detector in [
        detect_breakout_pattern,
        detect_flag_pattern,
        detect_double_top_bottom
    ]:
        result = detector(df)
        if result:
            patterns.append(result)

    if not patterns:
        return {
            "pattern_score": 0,
            "best_pattern": None,
            "patterns": [],
            "reason": "No clear pattern detected"
        }

    best = max(patterns, key=lambda x: x["confidence"])

    if best["confidence"] >= 75:
        score = 10
    elif best["confidence"] >= 65:
        score = 6
    else:
        score = 3

    return {
        "pattern_score": score,
        "best_pattern": best,
        "patterns": patterns,
        "reason": best["reason"]
    }