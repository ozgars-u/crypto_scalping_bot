import time
import requests

from utils.rate_limiter import news_limiter, telegram_limiter


def safe_request(method, url, max_retries=3, timeout=10, limiter=None, **kwargs):
    for attempt in range(1, max_retries + 1):
        try:
            if limiter:
                limiter.wait()

            response = requests.request(
                method=method,
                url=url,
                timeout=timeout,
                **kwargs
            )

            if response.status_code == 429:
                wait_time = attempt * 5
                print(f"Rate limit 429. {wait_time} saniye bekleniyor...")
                time.sleep(wait_time)
                continue

            if response.status_code >= 500:
                wait_time = attempt * 3
                print(f"Server error {response.status_code}. {wait_time} saniye bekleniyor...")
                time.sleep(wait_time)
                continue

            return response

        except requests.exceptions.RequestException as e:
            wait_time = attempt * 3
            print(f"API bağlantı hatası: {e}. {wait_time} saniye bekleniyor...")
            time.sleep(wait_time)

    return None


def safe_json_request(url, max_retries=3, timeout=10, limiter=news_limiter, **kwargs):
    response = safe_request(
        "GET",
        url,
        max_retries=max_retries,
        timeout=timeout,
        limiter=limiter,
        **kwargs
    )

    if response is None:
        return None

    if not response.text.strip():
        return None

    try:
        return response.json()
    except Exception as e:
        print(f"JSON parse hatası: {e}")
        return None


def safe_post_json(url, payload, max_retries=3, timeout=10, limiter=telegram_limiter, **kwargs):
    response = safe_request(
        "POST",
        url,
        max_retries=max_retries,
        timeout=timeout,
        limiter=limiter,
        json=payload,
        **kwargs
    )

    if response is None:
        return {"ok": False, "error": "No response"}

    try:
        return response.json()
    except Exception as e:
        print(f"POST JSON parse hatası: {e}")
        return {"ok": False, "error": str(e)}