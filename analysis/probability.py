DEFAULT_WEIGHTS = {
    "technical": 0.30,
    "smart_money": 0.18,
    "smc": 0.15,
    "pattern": 0.12,
    "mtf": 0.10,
    "market": 0.08,
    "coin": 0.04,
    "news": 0.03,
}


def clamp(value, min_value=0, max_value=100):
    return max(min_value, min(max_value, value))


def normalize(value, max_value):
    if max_value == 0:
        return 0
    return clamp((value / max_value) * 100)


def calculate_probability(
    technical_score=0,
    smart_money_score=0,
    smc_score=0,
    pattern_score=0,
    mtf_score=0,
    market_score=0,
    coin_score=0,
    news_score=0,
    weights=None,
):
    weights = weights or DEFAULT_WEIGHTS

    technical_norm = normalize(technical_score, 35)
    smart_norm = normalize(smart_money_score, 25)
    smc_norm = normalize(smc_score, 10)
    pattern_norm = normalize(pattern_score, 10)
    mtf_norm = normalize(max(mtf_score, 0), 12)
    market_norm = normalize(max(market_score, 0), 10)
    coin_norm = normalize(max(coin_score, 0), 10)
    news_norm = normalize(max(news_score, 0), 10)

    probability = (
        technical_norm * weights["technical"]
        + smart_norm * weights["smart_money"]
        + smc_norm * weights["smc"]
        + pattern_norm * weights["pattern"]
        + mtf_norm * weights["mtf"]
        + market_norm * weights["market"]
        + coin_norm * weights["coin"]
        + news_norm * weights["news"]
    )

    probability = round(clamp(probability), 1)

    if probability >= 85:
        quality = "A+ Institutional Grade"
    elif probability >= 75:
        quality = "A Strong Setup"
    elif probability >= 65:
        quality = "B Watchable Setup"
    elif probability >= 55:
        quality = "C Weak Watch"
    else:
        quality = "D No Trade"

    return {
        "probability": probability,
        "setup_quality": quality,
        "components": {
            "technical": round(technical_norm, 1),
            "smart_money": round(smart_norm, 1),
            "smc": round(smc_norm, 1),
            "pattern": round(pattern_norm, 1),
            "mtf": round(mtf_norm, 1),
            "market": round(market_norm, 1),
            "coin": round(coin_norm, 1),
            "news": round(news_norm, 1),
        },
        "weights": weights,
    }