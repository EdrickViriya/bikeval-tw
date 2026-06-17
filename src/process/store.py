"""
Small storage layer on top of sqlite.

For a class demo sqlite is plenty. In the report we explain what we'd swap
in (object storage + a warehouse) once the listing volume is too big for one
file. The serving queries here are simple on purpose.
"""

import sqlite3
import os

DB_PATH = os.environ.get("BIKEVAL_DB", "models/bikeval.db")


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            listing_id TEXT PRIMARY KEY,
            source TEXT,
            price_twd INTEGER,
            posted_date TEXT,
            brand TEXT,
            frame TEXT,
            groupset TEXT,
            model_year INTEGER,
            condition TEXT,
            predicted_twd REAL,
            deal_score REAL
        )
    """)
    conn.commit()


def upsert_listings(conn, rows):
    init_db(conn)
    conn.executemany("""
        INSERT OR REPLACE INTO listings
        (listing_id, source, price_twd, posted_date, brand, frame, groupset,
         model_year, condition, predicted_twd, deal_score)
        VALUES (:listing_id, :source, :price_twd, :posted_date, :brand, :frame,
                :groupset, :model_year, :condition, :predicted_twd, :deal_score)
    """, rows)
    conn.commit()


def top_deals(conn, limit=20):
    # deal_score = how far below predicted the asking price is (higher = better)
    cur = conn.execute("""
        SELECT listing_id, source, brand, frame, groupset, model_year,
               condition, price_twd, predicted_twd, deal_score
        FROM listings
        WHERE deal_score > 0.12
        ORDER BY deal_score DESC
        LIMIT ?
    """, (limit,))
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def market_summary(conn):
    cur = conn.execute("""
        SELECT frame, groupset, COUNT(*) n, AVG(price_twd) avg_price
        FROM listings
        GROUP BY frame, groupset
        ORDER BY n DESC
    """)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]
