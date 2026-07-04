from data.market_data import get_ohlcv


MTF_TIMEFRAMES = ["5m", "15m", "1h", "4h", "1d"]


def detect_tf_trend(df):
    close = df["close"]

    ema20 = close.ewm(span=20).mean().iloc[-1]
    ema50 = close.ewm(span=50).mean().iloc[-1]
    last_price = close.iloc[-1]

    if last_price > ema20 > ema50:
        return "BULLISH"

    if last_price < ema20 < ema50:
        return "BEARISH"

    return "NEUTRAL"


def score_tf_alignment(tf, trend, direction):
    if direction == "LONG":
        expected = "BULLISH"
    elif direction == "SHORT":
        expected = "BEARISH"
    else:
        return 0

    weights = {
        "5m": 1,
        "15m": 2,
        "1h": 3,
        "4h": 3,
        "1d": 3,
    }

    weight = weights.get(tf, 1)

    if trend == expected:
        return weight

    if trend == "NEUTRAL":
        return 0

    return -weight


def analyze_mtf_consensus(symbol, direction):
    breakdown = {}
    total_score = 0
    max_score = 12

    for tf in MTF_TIMEFRAMES:
        try:
            df = get_ohlcv(symbol, timeframe=tf, limit=100)
            trend = detect_tf_trend(df)
            score = score_tf_alignment(tf, trend, direction)

            breakdown[tf] = {
                "trend": trend,
                "score": score
            }

            total_score += score

        except Exception as e:
            breakdown[tf] = {
                "trend": "ERROR",
                "score": 0,
                "error": str(e)
            }

    if total_score >= 8:
        consensus = "STRONG_ALIGNMENT"
    elif total_score >= 4:
        consensus = "MEDIUM_ALIGNMENT"
    elif total_score <= -4:
        consensus = "CONFLICT"
    else:
        consensus = "WEAK_ALIGNMENT"

    return {
        "mtf_consensus_score": total_score,
        "mtf_max_score": max_score,
        "consensus": consensus,
        "breakdown": breakdown
    }