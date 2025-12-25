from fastapi import FastAPI, Request
import sqlite3
from pathlib import Path
from datetime import datetime

app = FastAPI()
DB_PATH = Path("data/retail.db")

# Create DB in WAL mode once at startup
def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.close()

init_db()  # run once when app starts

def get_conn():
    # Simple connection with a timeout; no PRAGMA here
    return sqlite3.connect(DB_PATH, timeout=10.0)

@app.get("/health")
async def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}

@app.post("/events")
async def ingest_event(req: Request):
    event = await req.json()

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO raw_transactions
        (txn_id, store_id, sku_id, qty, price, currency, txn_ts, channel, customer_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            event["txn_id"],
            event["store_id"],
            event["sku_id"],
            int(event["qty"]),
            float(event["price"]),
            event.get("currency", "GBP"),
            event["txn_ts"],
            event.get("channel", "online"),
            event.get("customer_id"),
        ],
    )
    conn.commit()
    conn.close()

    return {"status": "inserted", "txn_id": event["txn_id"]}
