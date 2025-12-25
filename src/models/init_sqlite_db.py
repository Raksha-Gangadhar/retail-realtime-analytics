import sqlite3
from pathlib import Path

DB_PATH = Path("data/retail.db")
DB_PATH.parent.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute(
    """
    CREATE TABLE IF NOT EXISTS raw_transactions (
        txn_id       TEXT PRIMARY KEY,
        store_id     TEXT,
        sku_id       TEXT,
        qty          INTEGER,
        price        REAL,
        currency     TEXT,
        txn_ts       TEXT,      -- ISO timestamp string
        channel      TEXT,
        customer_id  TEXT
    );
    """
)

conn.commit()
conn.close()
print("SQLite DB initialized at", DB_PATH)
