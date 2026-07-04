from data.market_data import get_multi_timeframe_data
from analysis.technical import analyze_full_technical
from analysis.smart_money import analyze_smart_money
from analysis.news import analyze_news
from analysis.patterns import analyze_patterns
from analysis.market_context import calculate_market_context_score
from analysis.smc import analyze_smc
from analysis.mtf_consensus import analyze_mtf_consensus
from analysis.probability import calculate_probability
from analysis.ai_coach import generate_ai_coach_comment
from analysis.risk_engine import (
    check_atr_gate,
    calculate_entry_sl_tp,
    check_minimum_rr,
    determine_grade,
    determine_leverage,
    classify_trade_risk,
)

try:
    from analysis.coin_intelligence import analyze_coin
except ImportError:
    analyze_coin = None

from config.settings import (
    TIMEFRAMES,
    MIN_SIGNAL_SCORE,
    MIN_WATCH_SCORE,
    SEND_WATCH_SIGNALS,
)


MAX_RAW_SCORE = 122


def normalize_score(raw_score, max_score=MAX_RAW_SCORE):
    score = (raw_score / max_score) * 100
    return round(max(0, min(100, score)), 1)


def build_debug_breakdown(
    technical=None,
    smart_money=None,
    news=None,
    coin=None,
    pattern=None,
    smc=None,
    mtf_consensus=None,
    raw_score=0,
    final_score=0,
):
    return {
        "technical": {
            "score": technical["final_technical_score"] if technical else 0,
            "max": 35,
            "direction": technical.get("primary_direction") if technical else None,
            "mtf_bonus": technical.get("mtf_bonus") if technical else 0,
            "timeframes": technical.get("timeframes") if technical else {},
        },
        "smart_money": {
            "score": smart_money["smart_money_score"] if smart_money else 0,
            "max": 25,
            "strength": smart_money.get("strength") if smart_money else None,
            "open_interest": smart_money.get("open_interest") if smart_money else {},
            "funding": smart_money.get("funding") if smart_money else {},
            "long_short_ratio": smart_money.get("long_short_ratio") if smart_money else {},
            "oi_delta": smart_money.get("oi_delta") if smart_money else {},
        },
        "news": {
            "score": news["news_score"] if news else 0,
            "max": 10,
            "hard_stop": news.get("hard_stop") if news else False,
            "reasons": news.get("reasons") if news else [],
        },
        "coin": {
            "score": coin.get("coin_score", 0) if coin else 0,
            "max": 10,
            "reasons": coin.get("reasons", []) if coin else [],
            "volume_24h_usdt": coin.get("volume_24h_usdt") if coin else None,
        },
        "pattern": {
            "score": pattern.get("pattern_score", 0) if pattern else 0,
            "name": pattern.get("pattern_name") if pattern else None,
            "direction": pattern.get("direction") if pattern else None,
            "details": pattern.get("details") if pattern else {},
        },
        "smc": {
            "score": smc.get("smc_score", 0) if smc else 0,
            "details": smc if smc else {},
        },
        "mtf_consensus": {
            "score": mtf_consensus.get("mtf_consensus_score", 0) if mtf_consensus else 0,
            "details": mtf_consensus if mtf_consensus else {},
        },
        "total": {
            "raw_score": round(raw_score, 2),
            "max_raw_score": MAX_RAW_SCORE,
            "final_score": final_score,
        },
    }


def ai_validator(technical, smart_money, news, coin, grade):
    if news.get("hard_stop"):
        return "BLOCKED", "High-impact news risk detected"

    if smart_money.get("strength") == "WEAK":
        return "CAUTION", "Smart Money confirmation is weak"

    if coin.get("coin_score", 0) <= -10:
        return "BLOCKED", "Coin-specific risk is too high"

    if grade in ["NO_TRADE", "WATCH"]:
        return "CAUTION", "Final score is not strong enough"

    return "FAVORABLE", "Setup passed technical, smart money, news, and risk filters"


def build_reason_text(technical, smart_money, news, coin):
    reasons = []

    reasons.append(f"Technical score: {technical['final_technical_score']}/35")
    reasons.append(f"Smart Money score: {smart_money['smart_money_score']}/25")

    if technical.get("mtf_bonus", 0) > 0:
        reasons.append(f"MTF bonus: +{technical['mtf_bonus']}")

    if news.get("news_score", 0) < 0:
        reasons.append("News risk detected")
    elif news.get("news_score", 0) > 0:
        reasons.append("Positive news impact")
    else:
        reasons.append("News impact neutral")

    if coin.get("coin_score", 0) != 0:
        reasons.append(f"Coin intelligence: {coin['coin_score']}")

    return ". ".join(reasons)


def build_invalidation_text(direction, stop_loss):
    if direction == "LONG":
        return f"Price moving below {stop_loss} invalidates the setup"
    if direction == "SHORT":
        return f"Price moving above {stop_loss} invalidates the setup"
    return "No clear direction"


def get_coin_result(symbol):
    if analyze_coin is None:
        return {
            "symbol": symbol,
            "coin_score": 0,
            "reasons": ["Coin Intelligence not active yet"],
            "breakdown": {},
        }

    return analyze_coin(symbol)


def no_trade_response(
    symbol,
    reason,
    decision="NO_TRADE",
    final_score=0,
    grade="NO_TRADE",
    technical=None,
    smart_money=None,
    news=None,
    coin=None,
    pattern=None,
    smc=None,
    mtf_consensus=None,
    raw_score=0,
    ai_verdict="CAUTION",
    ai_verdict_reason=None,
    probability=None,
):
    return {
        "symbol": symbol,
        "decision": decision,
        "final_score": final_score,
        "grade": grade,
        "reason": reason,
        "technical_score": technical["final_technical_score"] if technical else 0,
        "smart_money_score": smart_money["smart_money_score"] if smart_money else 0,
        "news_score": news["news_score"] if news else 0,
        "coin_score": coin.get("coin_score", 0) if coin else 0,
        "pattern": pattern,
        "pattern_score": pattern.get("pattern_score", 0) if pattern else 0,
        "smc": smc,
        "smc_score": smc.get("smc_score", 0) if smc else 0,
        "mtf_consensus": mtf_consensus,
        "mtf_consensus_score": mtf_consensus.get("mtf_consensus_score", 0) if mtf_consensus else 0,
        "probability": probability,
        "ai_verdict": ai_verdict,
        "ai_verdict_reason": ai_verdict_reason or reason,
        "debug_breakdown": build_debug_breakdown(
            technical=technical,
            smart_money=smart_money,
            news=news,
            coin=coin,
            pattern=pattern,
            smc=smc,
            mtf_consensus=mtf_consensus,
            raw_score=raw_score,
            final_score=final_score,
        ),
        "technical": technical,
        "smart_money": smart_money,
        "news": news,
        "coin": coin,
    }


def generate_signal(symbol):
    print(f"Analiz ediliyor: {symbol}")

    data = get_multi_timeframe_data(symbol, TIMEFRAMES)
    df_5m = data["5m"]

    atr_ok, atr_message = check_atr_gate(df_5m)

    if not atr_ok:
        return no_trade_response(
            symbol=symbol,
            reason=atr_message,
            ai_verdict_reason=atr_message,
        )

    technical = analyze_full_technical(symbol, data)
    direction = technical["primary_direction"]

    if direction not in ["LONG", "SHORT"]:
        return no_trade_response(
            symbol=symbol,
            reason="Technical direction is not clear",
            technical=technical,
            ai_verdict_reason="Technical direction is not clear",
        )

    smart_money = analyze_smart_money(symbol, price_direction=direction)
    news = analyze_news(symbol)
    coin = get_coin_result(symbol)
    pattern = analyze_patterns(df_5m)
    market_context = calculate_market_context_score(symbol, direction)
    smc = analyze_smc(df_5m, direction)
    mtf_consensus = analyze_mtf_consensus(symbol, direction)

    raw_score = (
        technical["final_technical_score"]
        + smart_money["smart_money_score"]
        + news["news_score"]
        + coin.get("coin_score", 0)
        + pattern.get("pattern_score", 0)
        + market_context.get("market_context_score", 0)
        + smc.get("smc_score", 0)
        + mtf_consensus.get("mtf_consensus_score", 0)
    )

    final_score = normalize_score(raw_score)

    probability = calculate_probability(
        technical_score=technical["final_technical_score"],
        smart_money_score=smart_money["smart_money_score"],
        smc_score=smc.get("smc_score", 0),
        pattern_score=pattern.get("pattern_score", 0),
        mtf_score=mtf_consensus.get("mtf_consensus_score", 0),
        market_score=market_context.get("market_context_score", 0),
        coin_score=coin.get("coin_score", 0),
        news_score=news.get("news_score", 0),
    )

    grade = determine_grade(final_score)
    leverage = determine_leverage(final_score)

    verdict, verdict_reason = ai_validator(
        technical,
        smart_money,
        news,
        coin,
        grade,
    )

    if verdict == "BLOCKED":
        return no_trade_response(
            symbol=symbol,
            reason=verdict_reason,
            final_score=final_score,
            grade=grade,
            technical=technical,
            smart_money=smart_money,
            news=news,
            coin=coin,
            pattern=pattern,
            smc=smc,
            mtf_consensus=mtf_consensus,
            raw_score=raw_score,
            ai_verdict=verdict,
            ai_verdict_reason=verdict_reason,
            probability=probability,
        )

    if final_score < MIN_WATCH_SCORE:
        return no_trade_response(
            symbol=symbol,
            reason=f"Final score too low: {final_score}/100",
            final_score=final_score,
            grade="NO_TRADE",
            technical=technical,
            smart_money=smart_money,
            news=news,
            coin=coin,
            pattern=pattern,
            smc=smc,
            mtf_consensus=mtf_consensus,
            raw_score=raw_score,
            ai_verdict=verdict,
            ai_verdict_reason=verdict_reason,
            probability=probability,
        )

    if final_score < MIN_SIGNAL_SCORE:
        return no_trade_response(
            symbol=symbol,
            decision="WATCH" if SEND_WATCH_SIGNALS else "NO_TRADE",
            reason=f"Watch only: {final_score}/100",
            final_score=final_score,
            grade="WATCH",
            technical=technical,
            smart_money=smart_money,
            news=news,
            coin=coin,
            pattern=pattern,
            smc=smc,
            mtf_consensus=mtf_consensus,
            raw_score=raw_score,
            ai_verdict=verdict,
            ai_verdict_reason=verdict_reason,
            probability=probability,
        )

    risk_data = calculate_entry_sl_tp(df_5m, direction)

    if risk_data is None:
        return no_trade_response(
            symbol=symbol,
            reason="Risk data could not be calculated",
            final_score=final_score,
            grade=grade,
            technical=technical,
            smart_money=smart_money,
            news=news,
            coin=coin,
            pattern=pattern,
            smc=smc,
            mtf_consensus=mtf_consensus,
            raw_score=raw_score,
            probability=probability,
        )

    if not check_minimum_rr(risk_data["risk_reward"]):
        return no_trade_response(
            symbol=symbol,
            reason="Risk/Reward is below 1:2",
            final_score=final_score,
            grade=grade,
            technical=technical,
            smart_money=smart_money,
            news=news,
            coin=coin,
            pattern=pattern,
            smc=smc,
            mtf_consensus=mtf_consensus,
            raw_score=raw_score,
            probability=probability,
        )

    trade_risk = classify_trade_risk(df_5m, direction)

    ai_coach_comment = generate_ai_coach_comment({
        "decision": direction,
        "probability": probability,
        "grade": grade,
        "trade_risk": trade_risk,
        "market_context": market_context,
        "smc": smc,
        "pattern": pattern,
    })

    return {
        "symbol": symbol,
        "decision": direction,
        "grade": grade,
        "final_score": final_score,
        "raw_score": round(raw_score, 2),
        "suggested_leverage": leverage,
        "trade_risk": trade_risk,
        "entry_price": risk_data["entry"],
        "stop_loss": risk_data["stop_loss"],
        "take_profit_1": risk_data["take_profit_1"],
        "take_profit_2": risk_data["take_profit_2"],
        "take_profit_3": risk_data["take_profit_3"],
        "risk_reward": risk_data["risk_reward"],
        "stop_type": risk_data["stop_type"],
        "technical_score": technical["final_technical_score"],
        "smart_money_score": smart_money["smart_money_score"],
        "news_score": news["news_score"],
        "coin_score": coin.get("coin_score", 0),
        "pattern": pattern,
        "pattern_score": pattern.get("pattern_score", 0) if pattern else 0,
        "market_context": market_context,
        "market_context_score": market_context.get("market_context_score", 0),
        "smc": smc,
        "smc_score": smc.get("smc_score", 0),
        "mtf_consensus": mtf_consensus,
        "mtf_consensus_score": mtf_consensus.get("mtf_consensus_score", 0),
        "probability": probability,
        "probability_score": probability.get("probability", 0) if probability else 0,
        "setup_quality": probability.get("setup_quality") if probability else None,
        "ai_coach_comment": ai_coach_comment,
        "ai_verdict": verdict,
        "ai_verdict_reason": verdict_reason,
        "reason": build_reason_text(technical, smart_money, news, coin),
        "invalidation": build_invalidation_text(direction, risk_data["stop_loss"]),
        "debug_breakdown": build_debug_breakdown(
            technical=technical,
            smart_money=smart_money,
            news=news,
            coin=coin,
            pattern=pattern,
            smc=smc,
            mtf_consensus=mtf_consensus,
            raw_score=raw_score,
            final_score=final_score,
        ),
        "technical": technical,
        "smart_money": smart_money,
        "news": news,
        "coin": coin,
    }