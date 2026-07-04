def generate_ai_coach_comment(signal):
    decision = signal.get("decision")
    probability = signal.get("probability", {}).get("probability", 0)
    grade = signal.get("grade")
    risk = signal.get("trade_risk", "N/A")

    comments = []

    if decision == "NO_TRADE":
        comments.append("Bu setup şu an işlem için yeterince güçlü değil.")
    elif decision == "WATCH":
        comments.append("Bu coin izlenebilir ama henüz giriş için tam teyit yok.")
    else:
        comments.append("Setup işlem için değerlendirilebilir.")

    if probability >= 80:
        comments.append("Olasılık güçlü görünüyor.")
    elif probability >= 65:
        comments.append("Olasılık orta seviyede, teyit beklemek mantıklı olabilir.")
    else:
        comments.append("Olasılık zayıf, dikkatli olmak gerekir.")

    if risk == "HIGH":
        comments.append("Risk seviyesi yüksek, düşük kaldıraç veya beklemek daha güvenli olabilir.")
    elif risk == "LOW":
        comments.append("Risk seviyesi düşük görünüyor.")

    market = signal.get("market_context", {})
    if market.get("overall_market_context") == "BEARISH" and decision == "LONG":
        comments.append("Genel market bearish olduğu için LONG işlemlerde ekstra dikkat gerekir.")

    smc = signal.get("smc", {})
    if smc.get("smc_score", 0) > 0:
        comments.append("SMC yapısı setup'ı destekliyor.")

    pattern = signal.get("pattern", {})
    best_pattern = pattern.get("best_pattern")
    if best_pattern:
        comments.append(f"Pattern tespit edildi: {best_pattern.get('pattern')}.")

    return " ".join(comments)