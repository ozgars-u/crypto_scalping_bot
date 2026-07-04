def detect_bos(df, lookback=20):
    recent = df.tail(lookback)

    previous_high = recent["high"].iloc[:-1].max()
    previous_low = recent["low"].iloc[:-1].min()
    last_close = recent["close"].iloc[-1]

    if last_close > previous_high:
        return {
            "type": "BOS",
            "direction": "LONG",
            "score": 5,
            "reason": "Break of Structure yukarı yönde"
        }

    if last_close < previous_low:
        return {
            "type": "BOS",
            "direction": "SHORT",
            "score": 5,
            "reason": "Break of Structure aşağı yönde"
        }

    return None


def detect_fvg(df):
    candles = df.tail(5)

    for i in range(2, len(candles)):
        c1 = candles.iloc[i - 2]
        c3 = candles.iloc[i]

        if c3["low"] > c1["high"]:
            return {
                "type": "FVG",
                "direction": "LONG",
                "score": 3,
                "reason": "Bullish Fair Value Gap bulundu",
                "zone": [round(c1["high"], 6), round(c3["low"], 6)]
            }

        if c3["high"] < c1["low"]:
            return {
                "type": "FVG",
                "direction": "SHORT",
                "score": 3,
                "reason": "Bearish Fair Value Gap bulundu",
                "zone": [round(c3["high"], 6), round(c1["low"], 6)]
            }

    return None


def detect_liquidity_sweep(df, lookback=20):
    recent = df.tail(lookback)

    previous_high = recent["high"].iloc[:-1].max()
    previous_low = recent["low"].iloc[:-1].min()

    last = recent.iloc[-1]

    if last["high"] > previous_high and last["close"] < previous_high:
        return {
            "type": "Liquidity Sweep",
            "direction": "SHORT",
            "score": 4,
            "reason": "Üst likidite alındı ve fiyat geri döndü"
        }

    if last["low"] < previous_low and last["close"] > previous_low:
        return {
            "type": "Liquidity Sweep",
            "direction": "LONG",
            "score": 4,
            "reason": "Alt likidite alındı ve fiyat geri döndü"
        }

    return None


def analyze_smc(df, direction):
    findings = []

    for detector in [detect_bos, detect_fvg, detect_liquidity_sweep]:
        result = detector(df)
        if result:
            findings.append(result)

    aligned = [
        item for item in findings
        if item.get("direction") == direction
    ]

    score = sum(item.get("score", 0) for item in aligned)
    score = min(score, 10)

    if not findings:
        reason = "Net SMC yapısı bulunamadı"
    elif aligned:
        reason = "SMC yapıları işlem yönünü destekliyor"
    else:
        reason = "SMC yapıları işlem yönüyle uyumsuz"

    return {
        "smc_score": score,
        "findings": findings,
        "aligned_findings": aligned,
        "reason": reason
    }