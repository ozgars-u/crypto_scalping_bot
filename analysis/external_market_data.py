import requests


def get_fear_greed_index():
    try:
        url = "https://api.alternative.me/fng/"
        response = requests.get(url, timeout=10)
        data = response.json()

        item = data["data"][0]

        return {
            "value": int(item["value"]),
            "classification": item["value_classification"]
        }

    except Exception as e:
        print(f"Fear & Greed alınamadı: {e}")
        return {
            "value": 50,
            "classification": "Neutral"
        }


def score_fear_greed(value):
    if value >= 85:
        return -3, "Extreme Greed, FOMO riski yüksek"

    if value >= 70:
        return -1, "Greed yüksek, dikkatli ol"

    if 40 <= value <= 60:
        return 2, "Market duyarlılığı nötr"

    if value <= 20:
        return -2, "Extreme Fear, volatilite riski yüksek"

    if value <= 35:
        return 1, "Fear bölgesi, dip fırsatları olabilir"

    return 0, "Duyarlılık nötr"