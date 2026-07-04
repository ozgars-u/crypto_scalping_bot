from datetime import datetime
from data.exchange_manager import get_binance


COIN_INTELLIGENCE_FLAGS = {
    # "SUI/USDT": {"score": -10, "reason": "Large token unlock risk"},
    # "AVAX/USDT": {"score": 10, "reason": "Major exchange listing"},
}


def get_manual_coin_score(symbol):
    flag = COIN_INTELLIGENCE_FLAGS.get(symbol)

    if flag:
        return flag["score"], flag["reason"]

    return 0, None


def get_24h_volume(symbol):
    try:
        client = get_binance()
        ticker = client.fetch_ticker(symbol)

        quote_volume = ticker.get("quoteVolume")

        if quote_volume is None:
            quote_volume = ticker.get("info", {}).get("quoteVolume", 0)

        return float(quote_volume)

    except Exception as e:
        print(f"24H volume çekilemedi ({symbol}): {e}")
        return 0


def score_liquidity(volume_usdt):
    if volume_usdt >= 1_000_000_000:
        return 5, "Çok yüksek likidite"

    if volume_usdt >= 300_000_000:
        return 4, "Yüksek likidite"

    if volume_usdt >= 100_000_000:
        return 3, "Orta likidite"

    if volume_usdt >= 30_000_000:
        return 1, "Düşük likidite"

    return -5, "Çok düşük likidite, slippage riski"


def unlock_score(symbol):
    return 0, "Token unlock kontrolü V2'de eklenecek"


def listing_score(symbol):
    return 0, "Listing kontrolü V2'de eklenecek"


def whale_score(symbol):
    return 0, "Whale alert V2'de eklenecek"


def analyze_coin(symbol):
    manual_score, manual_reason = get_manual_coin_score(symbol)

    volume = get_24h_volume(symbol)
    liquidity_score, liquidity_reason = score_liquidity(volume)

    unlock, unlock_reason = unlock_score(symbol)
    listing, listing_reason = listing_score(symbol)
    whale, whale_reason = whale_score(symbol)

    total_score = (
        manual_score
        + liquidity_score
        + unlock
        + listing
        + whale
    )

    total_score = max(-10, min(10, total_score))

    reasons = [
        reason for reason in [
            manual_reason,
            liquidity_reason,
            unlock_reason,
            listing_reason,
            whale_reason
        ]
        if reason
    ]

    return {
        "symbol": symbol,
        "coin_score": total_score,
        "volume_24h_usdt": round(volume, 2),
        "breakdown": {
            "manual": manual_score,
            "liquidity": liquidity_score,
            "unlock": unlock,
            "listing": listing,
            "whale": whale
        },
        "reasons": reasons,
        "timestamp": datetime.utcnow().isoformat()
    }