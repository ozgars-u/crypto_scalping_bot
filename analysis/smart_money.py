import requests
from data.exchange_manager import get_bybit


def format_symbol(symbol):
    return symbol.replace("/", "")


def get_open_interest_history(symbol="BTC/USDT", limit=24):
    client = get_bybit()

    try:
        return client.fetch_open_interest_history(
            format_symbol(symbol),
            timeframe="1h",
            limit=limit
        )
    except Exception as e:
        print(f"OI verisi çekilemedi ({symbol}): {e}")
        return []


def get_funding_rate(symbol="BTC/USDT"):
    client = get_bybit()

    try:
        funding = client.fetch_funding_rate(format_symbol(symbol))
        return float(funding.get("fundingRate", 0))
    except Exception as e:
        print(f"Funding rate çekilemedi ({symbol}): {e}")
        return 0.0


def get_long_short_ratio(symbol="BTC/USDT"):
    url = "https://api.bybit.com/v5/market/account-ratio"

    params = {
        "category": "linear",
        "symbol": format_symbol(symbol),
        "period": "15min",
        "limit": 1
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        result = data.get("result", {}).get("list", [])

        if result:
            buy_ratio = float(result[0]["buyRatio"])
            sell_ratio = float(result[0]["sellRatio"])
            return buy_ratio, sell_ratio

        return 0.5, 0.5

    except Exception as e:
        print(f"Long/Short ratio çekilemedi ({symbol}): {e}")
        return 0.5, 0.5


def calculate_oi_delta(oi_history):
    if not oi_history or len(oi_history) < 2:
        return 0.0

    try:
        first = float(oi_history[0]["openInterestValue"])
        last = float(oi_history[-1]["openInterestValue"])

        if first == 0:
            return 0.0

        return ((last - first) / first) * 100

    except Exception as e:
        print(f"OI delta hesaplanamadı: {e}")
        return 0.0


def detect_oi_direction(oi_delta):
    if oi_delta > 1:
        return "RISING"
    if oi_delta < -1:
        return "FALLING"
    return "FLAT"


def score_open_interest(price_direction, oi_direction):
    if price_direction in ["LONG", "SHORT"] and oi_direction == "RISING":
        return 7, "OI yükseliyor, piyasaya yeni pozisyon giriyor"

    if oi_direction == "FLAT":
        return 4, "OI yatay, nötr"

    if oi_direction == "FALLING":
        return 3, "OI düşüyor, pozisyon kapanıyor olabilir"

    return 2, "OI belirsiz"


def score_oi_delta(oi_delta):
    abs_delta = abs(oi_delta)

    if abs_delta >= 5:
        return 3, "OI delta güçlü"

    if abs_delta >= 2:
        return 2, "OI delta orta"

    if abs_delta > 0.5:
        return 1, "OI delta zayıf"

    return 0, "OI delta önemsiz"


def score_funding(funding_rate):
    abs_funding = abs(funding_rate)

    if abs_funding <= 0.0001:
        return 5, "Funding sağlıklı"

    if abs_funding <= 0.0003:
        return 3, "Funding biraz kalabalık"

    if abs_funding <= 0.0007:
        return 1, "Funding riskli"

    return 0, "Funding aşırı, kalabalık trade riski"


def score_long_short_ratio(price_direction, buy_ratio, sell_ratio):
    if 0.45 <= buy_ratio <= 0.55:
        return 5, "Long/Short dengeli"

    if 0.40 <= buy_ratio <= 0.60:
        return 4, "Long/Short hafif dengesiz ama kabul edilebilir"

    if price_direction == "LONG" and buy_ratio > 0.70:
        return 1, "Long tarafı çok kalabalık"

    if price_direction == "SHORT" and sell_ratio > 0.70:
        return 1, "Short tarafı çok kalabalık"

    return 3, "Long/Short orta riskli"


def score_liquidation_zones(symbol, price_direction):
    return 2, "Liquidation data yok, nötr puan verildi"


def analyze_smart_money(symbol="BTC/USDT", price_direction="NEUTRAL"):
    oi_history = get_open_interest_history(symbol)
    oi_delta = calculate_oi_delta(oi_history)
    oi_direction = detect_oi_direction(oi_delta)

    funding_rate = get_funding_rate(symbol)
    buy_ratio, sell_ratio = get_long_short_ratio(symbol)

    oi_score, oi_reason = score_open_interest(price_direction, oi_direction)
    oi_delta_score, oi_delta_reason = score_oi_delta(oi_delta)
    funding_score, funding_reason = score_funding(funding_rate)
    ratio_score, ratio_reason = score_long_short_ratio(
        price_direction,
        buy_ratio,
        sell_ratio
    )
    liquidation_score, liquidation_reason = score_liquidation_zones(
        symbol,
        price_direction
    )

    total_score = (
        oi_score
        + funding_score
        + ratio_score
        + liquidation_score
        + oi_delta_score
    )

    if total_score >= 20:
        strength = "STRONG"
    elif total_score >= 14:
        strength = "MEDIUM"
    else:
        strength = "WEAK"

    return {
        "symbol": symbol,
        "smart_money_score": total_score,
        "strength": strength,
        "price_direction": price_direction,
        "open_interest": {
            "score": oi_score,
            "reason": oi_reason,
            "oi_delta_percent": oi_delta,
            "oi_direction": oi_direction
        },
        "funding": {
            "score": funding_score,
            "rate": funding_rate,
            "reason": funding_reason
        },
        "long_short_ratio": {
            "score": ratio_score,
            "buy_ratio": buy_ratio,
            "sell_ratio": sell_ratio,
            "reason": ratio_reason
        },
        "liquidation": {
            "score": liquidation_score,
            "reason": liquidation_reason
        },
        "oi_delta": {
            "score": oi_delta_score,
            "reason": oi_delta_reason
        }
    }