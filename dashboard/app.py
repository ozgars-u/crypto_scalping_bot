from flask import Flask, jsonify
from scanner.scanner import scan_all_coins
from database.db import get_open_signals, get_recent_signals, get_performance_stats

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <h1>Crypto Scalping Bot Dashboard</h1>
    <p>Dashboard aktif.</p>
    <ul>
        <li><a href="/scan">Scan Market</a></li>
        <li><a href="/open-signals">Open Signals</a></li>
        <li><a href="/recent-signals">Recent Signals</a></li>
        <li><a href="/stats">Performance Stats</a></li>
    </ul>
    """


@app.route("/scan")
def scan():
    result = scan_all_coins(
        send_to_telegram=False,
        save_to_db=False
    )
    return jsonify(result)


@app.route("/open-signals")
def open_signals():
    return jsonify(get_open_signals())


@app.route("/recent-signals")
def recent_signals():
    return jsonify(get_recent_signals(limit=20))


@app.route("/stats")
def stats():
    return jsonify(get_performance_stats())


if __name__ == "__main__":
    app.run(debug=True, port=5000)