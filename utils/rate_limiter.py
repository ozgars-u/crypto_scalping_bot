import time


class RateLimiter:
    def __init__(self, min_interval_seconds=1.0):
        self.min_interval_seconds = min_interval_seconds
        self.last_call_time = 0

    def wait(self):
        now = time.time()
        elapsed = now - self.last_call_time

        if elapsed < self.min_interval_seconds:
            time.sleep(self.min_interval_seconds - elapsed)

        self.last_call_time = time.time()


binance_limiter = RateLimiter(1.0)
bybit_limiter = RateLimiter(1.5)
news_limiter = RateLimiter(5.0)
telegram_limiter = RateLimiter(0.5)