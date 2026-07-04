from datetime import datetime
from zoneinfo import ZoneInfo

from config.settings import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from utils.api_manager import safe_post_json


def get_local_time():
    return datetime.now(
        ZoneInfo("America/New_York")
    ).strftime("%Y-%m-%d %I:%M %p %Z")


def send_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }

    return safe_post_json(url, payload)


def format_signal_message(signal):
    direction = signal["decision"]

    direction_emoji = "🟢" if direction == "LONG" else "🔴"

    risk_emoji = {
        "LOW": "🟢",
        "MEDIUM": "🟡",
        "HIGH": "🔴"
    }.get(signal.get("trade_risk"), "⚪")

    now = get_local_time()

    message = (
        f"{direction_emoji} <b>{direction} SIGNAL</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"🪙 <b>Coin:</b> {signal['symbol']}\n"
        f"⭐ <b>Grade:</b> {signal['grade']}\n"
        f"📊 <b>Score:</b> {signal['final_score']}/100\n"
        f"⚡ <b>Leverage:</b> {signal['suggested_leverage']}x\n"
        f"⚠️ <b>Risk:</b> {risk_emoji} {signal.get('trade_risk', 'N/A')}\n\n"
        f"📍 <b>Entry:</b> {signal['entry_price']}\n"
        f"🛑 <b>Stop Loss:</b> {signal['stop_loss']}\n"
        f"🎯 <b>TP1:</b> {signal['take_profit_1']}\n"
        f"🎯 <b>TP2:</b> {signal['take_profit_2']}\n"
        f"🎯 <b>TP3:</b> {signal['take_profit_3']}\n"
        f"⚖️ <b>Risk/Reward:</b> 1:{signal['risk_reward']}\n\n"
        f"🧠 <b>Why:</b>\n"
        f"{signal.get('reason', 'N/A')}\n\n"
        f"❌ <b>Invalidation:</b>\n"
        f"{signal.get('invalidation', 'N/A')}\n\n"
        f"🕒 <b>Time:</b> {now}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<i>Manual trade only. Bot does not open orders.</i>"
    )

    return message


def format_watch_message(signal):
    now = get_local_time()

    pattern = signal.get("pattern", {})
    best_pattern = pattern.get("best_pattern") if pattern else None

    message = (
        f"👀 <b>WATCH LIST</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"🪙 <b>Coin:</b> {signal['symbol']}\n"
        f"⭐ <b>Grade:</b> {signal.get('grade', 'WATCH')}\n"
        f"📊 <b>Score:</b> {signal['final_score']}/100\n\n"
        f"⚠️ <b>Henüz işlem açma.</b>\n\n"
        f"<b>Reason:</b>\n"
        f"{signal.get('reason', '')}\n\n"
    )

    if best_pattern:
        message += (
            f"📈 <b>Pattern</b>\n"
            f"{best_pattern['pattern']}\n"
            f"Confidence: {best_pattern['confidence']}%\n"
            f"Direction: {best_pattern['direction']}\n"
            f"Activation: {best_pattern['activation_price']}\n\n"
        )

    message += (
        f"📊 <b>Score Breakdown</b>\n"
        f"Technical: {signal.get('technical_score', 0)}/35\n"
        f"Smart Money: {signal.get('smart_money_score', 0)}/25\n"
        f"News: {signal.get('news_score', 0)}/10\n"
        f"Coin: {signal.get('coin_score', 0)}/10\n"
        f"Pattern: {signal.get('pattern_score', 0)}/10\n\n"
        f"🕒 <b>{now}</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🔔 <i>Breakout veya teyit bekleniyor.</i>"
    )

    return message


def send_signal(signal):
    decision = signal.get("decision")

    if decision == "NO_TRADE":
        return {"ok": True, "skipped": "NO_TRADE not sent"}

    if decision == "WATCH":
        message = format_watch_message(signal)
    else:
        message = format_signal_message(signal)

    return send_message(message)


def format_scan_summary_message(total_coins, signals_found, no_trade_count, error_count):
    now = get_local_time()

    message = (
        f"📊 <b>Scan Summary</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>Total Coins:</b> {total_coins}\n"
        f"<b>Signals Found:</b> {signals_found}\n"
        f"<b>No Trade:</b> {no_trade_count}\n"
        f"<b>Errors:</b> {error_count}\n\n"
        f"🕒 <b>Time:</b> {now}\n"
        f"━━━━━━━━━━━━━━━━━━"
    )

    return message


def send_scan_summary(total_coins, signals_found, no_trade_count, error_count):
    message = format_scan_summary_message(
        total_coins,
        signals_found,
        no_trade_count,
        error_count
    )
    return send_message(message)


def format_analysis_report(signal):
    now = get_local_time()
    debug = signal.get("debug_breakdown", {})

    technical = debug.get("technical", {})
    smart = debug.get("smart_money", {})
    news = debug.get("news", {})
    coin = debug.get("coin", {})
    total = debug.get("total", {})

    decision = signal.get("decision", "N/A")
    emoji = "🟢" if decision == "LONG" else "🔴" if decision == "SHORT" else "🟡"

    message = (
        f"{emoji} <b>FULL ANALYSIS REPORT</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"🪙 <b>Coin:</b> {signal.get('symbol')}\n"
        f"📌 <b>Decision:</b> {decision}\n"
        f"⭐ <b>Grade:</b> {signal.get('grade')}\n"
        f"🎯 <b>Score:</b> {signal.get('final_score')}/100\n\n"
        f"📊 <b>Score Breakdown</b>\n"
        f"Technical: {technical.get('score', 0)} / {technical.get('max', 35)}\n"
        f"Smart Money: {smart.get('score', 0)} / {smart.get('max', 25)}\n"
        f"News: {news.get('score', 0)} / {news.get('max', 10)}\n"
        f"Coin: {coin.get('score', 0)} / {coin.get('max', 10)}\n"
        f"Raw Score: {total.get('raw_score', 0)} / {total.get('max_raw_score', 122)}\n"
    )

    # Probability Engine
    probability = signal.get("probability", {})

    message += (
        f"\n🎲 <b>Probability Engine</b>\n"
        f"Probability: {probability.get('probability', 'N/A')}%\n"
        f"Setup Quality: {probability.get('setup_quality', 'N/A')}\n\n"
    )

    # Pattern bloğu
    pattern = signal.get("pattern", {})
    best_pattern = pattern.get("best_pattern") if pattern else None

    message += (
        f"📈 <b>Pattern</b>\n"
        f"Score: {signal.get('pattern_score', 0)} /10\n"
    )

    if best_pattern:
        message += (
            f"Pattern: {best_pattern.get('pattern')}\n"
            f"Direction: {best_pattern.get('direction')}\n"
            f"Confidence: {best_pattern.get('confidence')}%\n"
            f"Activation: {best_pattern.get('activation_price')}\n"
            f"Reason: {best_pattern.get('reason')}\n\n"
        )
    else:
        message += "No clear pattern detected\n\n"

    message += (
        f"💰 <b>Smart Money</b>\n"
        f"Strength: {smart.get('strength')}\n"
        f"OI: {smart.get('open_interest', {}).get('score', 'N/A')} | "
        f"{smart.get('open_interest', {}).get('reason', '')}\n"
        f"Funding: {smart.get('funding', {}).get('score', 'N/A')} | "
        f"{smart.get('funding', {}).get('reason', '')}\n"
        f"Long/Short: {smart.get('long_short_ratio', {}).get('score', 'N/A')} | "
        f"{smart.get('long_short_ratio', {}).get('reason', '')}\n\n"
        f"📰 <b>News</b>\n"
        f"Hard Stop: {news.get('hard_stop')}\n"
        f"Reasons: {', '.join(news.get('reasons', [])) or 'None'}\n\n"
    )

    # Market Context bloğu
    market = signal.get("market_context", {})

    message += (
        f"🌍 <b>Market Context</b>\n"
        f"Overall: {market.get('overall_market_context', 'N/A')}\n"
        f"BTC 4H: {market.get('btc_4h_trend', 'N/A')}\n"
        f"BTC 1D: {market.get('btc_1d_trend', 'N/A')}\n"
        f"Fear & Greed: {market.get('fear_greed', {}).get('value', 'N/A')} "
        f"({market.get('fear_greed', {}).get('classification', 'N/A')})\n"
        f"Market Score: {market.get('market_context_score', 0)}\n\n"
    )

    # MTF Consensus bloğu
    mtf = signal.get("mtf_consensus", {})
    breakdown = mtf.get("breakdown", {})

    message += (
        f"🧭 <b>MTF Consensus</b>\n"
        f"Consensus: {mtf.get('consensus', 'N/A')}\n"
        f"Score: {mtf.get('mtf_consensus_score', 0)} / {mtf.get('mtf_max_score', 12)}\n"
    )

    for tf, info in breakdown.items():
        message += (
            f"{tf}: {info.get('trend', 'N/A')} "
            f"({info.get('score', 0)})\n"
        )

    message += "\n"

    # SMC Analysis bloğu
    smc = signal.get("smc", {})
    findings = smc.get("findings", [])

    message += (
        f"💎 <b>SMC Analysis</b>\n"
        f"Score: {signal.get('smc_score', 0)} /10\n"
        f"Reason: {smc.get('reason', 'N/A')}\n"
    )

    if findings:
        for item in findings[:3]:
            zone = item.get("zone")
            zone_text = f" | Zone: {zone}" if zone else ""
            message += (
                f"• {item.get('type')} | {item.get('direction')} | "
                f"+{item.get('score')} | {item.get('reason')}{zone_text}\n"
            )
    else:
        message += "• Net SMC yapısı bulunamadı\n"

    message += "\n"

    # AI Coach bloğu
    message += (
        f"🤖 <b>AI Coach</b>\n"
        f"{signal.get('ai_coach_comment', 'N/A')}\n\n"
    )

    message += (
        f"🧠 <b>Reason</b>\n"
        f"{signal.get('reason', 'N/A')}\n\n"
    )

    if decision not in ("NO_TRADE", "WATCH"):
        message += (
            f"💵 <b>Trade Plan</b>\n"
            f"Entry: {signal.get('entry_price')}\n"
            f"SL: {signal.get('stop_loss')}\n"
            f"TP1: {signal.get('take_profit_1')}\n"
            f"TP2: {signal.get('take_profit_2')}\n"
            f"TP3: {signal.get('take_profit_3')}\n"
            f"Leverage: {signal.get('suggested_leverage')}x\n\n"
        )
    elif decision == "WATCH":
        message += (
            f"👀 <b>Watch Only</b>\n"
            f"Score not yet at signal threshold.\n"
            f"Monitor for further confirmation.\n\n"
        )

    message += (
        f"🕒 <b>Time:</b> {now}\n"
        f"━━━━━━━━━━━━━━━━━━"
    )

    return message


def send_analysis_report(signal):
    return send_message(format_analysis_report(signal))


def format_stats_message(stats):
    now = get_local_time()

    return (
        f"📊 <b>PERFORMANCE STATS</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>Total Trades:</b> {stats['total_trades']}\n"
        f"<b>Wins:</b> {stats['wins']}\n"
        f"<b>Losses:</b> {stats['losses']}\n"
        f"<b>Win Rate:</b> {stats['win_rate']}%\n"
        f"<b>Avg PnL:</b> {stats['avg_pnl']}%\n"
        f"<b>Total PnL:</b> {stats['total_pnl']}%\n\n"
        f"🕒 <b>Time:</b> {now}\n"
        f"━━━━━━━━━━━━━━━━━━"
    )


def send_stats(stats):
    return send_message(format_stats_message(stats))


def format_watchlist_message(watch_items):
    now = get_local_time()

    if not watch_items:
        return (
            f"👀 <b>WATCH LIST</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"Şu an izlemeye değer fırsat yok.\n\n"
            f"🕒 <b>Time:</b> {now}"
        )

    message = (
        f"👀 <b>WATCH LIST</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
    )

    for item in watch_items:
        pattern = item.get("pattern", {})
        best = pattern.get("best_pattern") if pattern else None

        message += (
            f"🪙 <b>{item.get('symbol')}</b>\n"
            f"Direction: {item.get('technical', {}).get('primary_direction', 'N/A')}\n"
            f"Score: {item.get('final_score')}/100\n"
            f"Grade: {item.get('grade')}\n"
        )

        if best:
            message += (
                f"Pattern: {best.get('pattern')}\n"
                f"Activation: {best.get('activation_price')}\n"
            )

        message += "━━━━━━━━━━━━━━\n"

    message += f"\n🕒 <b>Time:</b> {now}"

    return message


def send_watchlist(watch_items):
    return send_message(format_watchlist_message(watch_items))


def format_market_context_message(market):
    fg = market.get("fear_greed", {})

    score = market.get("market_context_score", 0)

    if score >= 5:
        emoji = "🟢"
    elif score >= 0:
        emoji = "🟡"
    else:
        emoji = "🔴"

    reasons = market.get("reason", [])

    if isinstance(reasons, list):
        summary = "\n".join([f"• {r}" for r in reasons])
    else:
        summary = f"• {reasons}" if reasons else "None"

    return (
        f"🌍 <b>MARKET INTELLIGENCE</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"{emoji} <b>Overall Bias</b>\n"
        f"{market.get('overall_market_context')}\n\n"
        f"📈 <b>BTC 4H</b>\n"
        f"{market.get('btc_4h_trend')}\n\n"
        f"📈 <b>BTC 1D</b>\n"
        f"{market.get('btc_1d_trend')}\n\n"
        f"😱 <b>Fear & Greed</b>\n"
        f"{fg.get('value')} ({fg.get('classification')})\n\n"
        f"📊 <b>Market Score</b>\n"
        f"{score}\n\n"
        f"🤖 <b>AI Summary</b>\n"
        f"{summary}"
    )


def send_market_context(market):
    return send_message(
        format_market_context_message(market)
    )