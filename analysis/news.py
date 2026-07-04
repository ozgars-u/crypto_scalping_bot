from datetime import datetime, timedelta
from utils.api_manager import safe_json_request


MANUAL_NEWS_FLAGS = {
    # "BTC/USDT": {"score": 10, "reason": "Positive ETF news"},
    # "ETH/USDT": {"score": -10, "reason": "Negative SEC news"},
}

_CALENDAR_CACHE = {
    "data": None,
    "fetched_at": None
}


def get_cached_calendar_events(cache_minutes=15):
    now = datetime.utcnow()

    if (
        _CALENDAR_CACHE["data"] is not None
        and _CALENDAR_CACHE["fetched_at"] is not None
        and now - _CALENDAR_CACHE["fetched_at"] < timedelta(minutes=cache_minutes)
    ):
        return _CALENDAR_CACHE["data"]

    url = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"

    events = safe_json_request(
        url,
        max_retries=1,
        timeout=10,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    if events is None:
        return _CALENDAR_CACHE["data"] or []

    _CALENDAR_CACHE["data"] = events
    _CALENDAR_CACHE["fetched_at"] = now

    return events


def get_economic_calendar_risk():
    events = get_cached_calendar_events()

    if not events:
        return []

    now = datetime.utcnow()
    risk_window_start = now - timedelta(minutes=30)
    risk_window_end = now + timedelta(hours=2)

    keywords = [
        "CPI",
        "Core CPI",
        "PCE",
        "Core PCE",
        "FOMC",
        "Fed",
        "Interest Rate",
        "Non-Farm",
        "NFP",
        "Powell"
    ]

    risky_events = []

    for event in events:
        if event.get("impact") != "High":
            continue

        title = event.get("title", "")
        event_time_str = event.get("date")

        if not event_time_str:
            continue

        try:
            event_time = datetime.fromisoformat(
                event_time_str.replace("Z", "+00:00")
            ).replace(tzinfo=None)
        except Exception:
            continue

        if risk_window_start <= event_time <= risk_window_end:
            if any(k.lower() in title.lower() for k in keywords):
                risky_events.append({
                    "title": title,
                    "time": event_time_str,
                    "country": event.get("country", "")
                })

    return risky_events


def get_manual_news_score(symbol):
    flag = MANUAL_NEWS_FLAGS.get(symbol)

    if flag:
        return flag["score"], flag["reason"]

    return 0, None


def get_exchange_risk():
    return 0, None


def analyze_news(symbol):
    calendar_events = get_economic_calendar_risk()

    calendar_score = 0
    calendar_reason = None
    hard_stop = False

    if calendar_events:
        calendar_score = -10
        hard_stop = True

        titles = ", ".join([e["title"] for e in calendar_events])
        calendar_reason = f"Yaklaşan yüksek etkili haber: {titles}"

    manual_score, manual_reason = get_manual_news_score(symbol)
    exchange_score, exchange_reason = get_exchange_risk()

    total_score = calendar_score + manual_score + exchange_score
    total_score = max(-20, min(10, total_score))

    reasons = [
        r for r in [calendar_reason, manual_reason, exchange_reason]
        if r
    ]

    return {
        "symbol": symbol,
        "news_score": total_score,
        "hard_stop": hard_stop,
        "reasons": reasons,
        "calendar_events": calendar_events
    }