import sqlite3
from datetime import datetime
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "bot.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # sonuçları dict gibi okumayı sağlar
    return conn


def init_db():
    """
    Veritabanını ve tabloları oluşturur. Bot ilk çalıştığında bir kere çağrılır.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            direction TEXT NOT NULL,
            setup_type TEXT,
            entry_price REAL,
            stop_loss REAL,
            take_profit_1 REAL,
            take_profit_2 REAL,
            risk_reward REAL,
            technical_score REAL,
            smart_money_score REAL,
            news_score REAL,
            coin_score REAL,
            final_score REAL,
            grade TEXT,
            suggested_leverage INTEGER,
            reason TEXT,
            invalidation TEXT,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'OPEN'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            signal_id INTEGER NOT NULL,
            outcome TEXT,
            exit_price REAL,
            pnl_percent REAL,
            closed_at TEXT,
            FOREIGN KEY (signal_id) REFERENCES signals (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume REAL,
            UNIQUE(symbol, timeframe, timestamp)
        )
    """)

    conn.commit()
    conn.close()
    print("Veritabanı hazır.")


def save_signal(signal_data):
    """
    Yeni bir sinyali veritabanına kaydeder.
    signal_data bir dictionary olmalı.
    Döndürür: yeni signal_id
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO signals (
            symbol, direction, setup_type, entry_price, stop_loss,
            take_profit_1, take_profit_2, risk_reward,
            technical_score, smart_money_score, news_score, coin_score,
            final_score, grade, suggested_leverage,
            reason, invalidation, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        signal_data.get("symbol"),
        signal_data.get("direction"),
        signal_data.get("setup_type"),
        signal_data.get("entry_price"),
        signal_data.get("stop_loss"),
        signal_data.get("take_profit_1"),
        signal_data.get("take_profit_2"),
        signal_data.get("risk_reward"),
        signal_data.get("technical_score"),
        signal_data.get("smart_money_score"),
        signal_data.get("news_score"),
        signal_data.get("coin_score"),
        signal_data.get("final_score"),
        signal_data.get("grade"),
        signal_data.get("suggested_leverage"),
        signal_data.get("reason"),
        signal_data.get("invalidation"),
        datetime.utcnow().isoformat()
    ))

    signal_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return signal_id


def get_recent_signals(limit=10):
    """
    Son N sinyali getirir (dashboard ve kontrol için).
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM signals
        ORDER BY created_at DESC
        LIMIT ?
    """, (limit,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_open_signals(symbol=None):
    """
    Henüz kapanmamış (status='OPEN') sinyalleri getirir.
    Performans takibi için kullanılacak.
    """
    conn = get_connection()
    cursor = conn.cursor()

    if symbol:
        cursor.execute("SELECT * FROM signals WHERE status = 'OPEN' AND symbol = ?", (symbol,))
    else:
        cursor.execute("SELECT * FROM signals WHERE status = 'OPEN'")

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def close_signal(signal_id, outcome, exit_price, pnl_percent):
    """
    Bir sinyali kapatır ve performans tablosuna kaydeder.
    outcome: 'TP1_HIT', 'TP2_HIT', 'SL_HIT', 'MANUAL_CLOSE'
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE signals SET status = 'CLOSED' WHERE id = ?
    """, (signal_id,))

    cursor.execute("""
        INSERT INTO performance (signal_id, outcome, exit_price, pnl_percent, closed_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        signal_id,
        outcome,
        exit_price,
        pnl_percent,
        datetime.utcnow().isoformat()
    ))

    conn.commit()
    conn.close()


def has_open_signal(symbol, direction):
    """
    Aynı coin ve aynı yönde açık sinyal var mı kontrol eder.
    Duplicate signal engellemek için kullanılır.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM signals
        WHERE symbol = ?
          AND direction = ?
          AND status = 'OPEN'
        LIMIT 1
    """, (symbol, direction))

    row = cursor.fetchone()
    conn.close()

    return row is not None

def get_performance_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            COUNT(*) as total_trades,
            SUM(CASE WHEN outcome IN ('TP1_HIT', 'TP2_HIT', 'TP3_HIT') THEN 1 ELSE 0 END) as wins,
            SUM(CASE WHEN outcome = 'SL_HIT' THEN 1 ELSE 0 END) as losses,
            AVG(pnl_percent) as avg_pnl,
            SUM(pnl_percent) as total_pnl
        FROM performance
    """)

    row = cursor.fetchone()
    conn.close()

    total = row["total_trades"] or 0
    wins = row["wins"] or 0
    losses = row["losses"] or 0
    avg_pnl = row["avg_pnl"] or 0
    total_pnl = row["total_pnl"] or 0

    win_rate = (wins / total * 100) if total > 0 else 0

    return {
        "total_trades": total,
        "wins": wins,
        "losses": losses,
        "win_rate": round(win_rate, 2),
        "avg_pnl": round(avg_pnl, 2),
        "total_pnl": round(total_pnl, 2)
    }
