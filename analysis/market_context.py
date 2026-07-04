from data.market_data import get_ohlcv
from analysis.external_market_data import get_fear_greed_index, score_fear_greed


def calculate_trend(df):
    last_close = df["close"].iloc[-1]
    ema20 = df["close"].ewm(span=20).mean().iloc[-1]
    ema50 = df["close"].ewm(span=50).mean().iloc[-1]

    if last_close > ema20 > ema50:
        return "BULLISH", 5

    if last_close < ema20 < ema50:
        return "BEARISH", -5

    return "NEUTRAL", 0


def analyze_btc_context():
    btc_4h = get_ohlcv("BTC/USDT", timeframe="4h", limit=100)
    btc_1d = get_ohlcv("BTC/USDT", timeframe="1d", limit=100)

    trend_4h, score_4h = calculate_trend(btc_4h)
    trend_1d, score_1d = calculate_trend(btc_1d)

    total_score = score_4h + score_1d

    if total_score >= 5:
        overall = "BULLISH"
    elif total_score <= -5:
        overall = "BEARISH"
    else:
        overall = "NEUTRAL"

    return {
        "btc_4h_trend": trend_4h,
        "btc_1d_trend": trend_1d,
        "btc_context_score": total_score,
        "overall_market_bias": overall,
    }


def analyze_market_context(symbol, direction):
    btc_context = analyze_btc_context()

    fg = get_fear_greed_index()
    fg_score, fg_reason = score_fear_greed(fg["value"])

    score = 0
    reasons = []

    market_bias = btc_context["overall_market_bias"]

    if direction == "LONG" and market_bias == "BULLISH":
        score += 5
        reasons.append("BTC higher timeframe bullish, LONG destekleniyor")

    elif direction == "SHORT" and market_bias == "BEARISH":
        score += 5
        reasons.append("BTC higher timeframe bearish, SHORT destekleniyor")

    elif market_bias == "NEUTRAL":
        reasons.append("BTC market context nötr")

    else:
        score -= 5
        reasons.append("BTC higher timeframe yönü bu işleme ters")

    score += fg_score
    reasons.append(f"Fear & Greed: {fg['value']} ({fg['classification']}) - {fg_reason}")

    if score >= 5:
        overall = "BULLISH"
    elif score <= -5:
        overall = "BEARISH"
    else:
        overall = "NEUTRAL"

    return {
        "market_context_score": score,
        "overall_market_context": overall,
        "market_bias": market_bias,
        "btc_4h_trend": btc_context["btc_4h_trend"],
        "btc_1d_trend": btc_context["btc_1d_trend"],
        "fear_greed": fg,
        "fear_greed_score": fg_score,
        "reason": reasons,
    }


def calculate_market_context_score(symbol, direction):
    return analyze_market_context(symbol, direction)