import sqlite3
import time
import requests
from pathlib import Path

DB_PATH = Path("data/retail.db")
INGEST_URL = "http://127.0.0.1:8000/events"

SLEEP_SECONDS = 0.1  # slow and safe

def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT txn_id, store_id, sku_id, qty, price, currency, txn_ts, channel, customer_id
        FROM raw_transactions
        ORDER BY txn_ts
        """
    )

    count = 0
    for (
        txn_id,
        store_id,
        sku_id,
        qty,
        price,
        currency,
        txn_ts,
        channel,
        customer_id,
    ) in cur:
        event = {
            "txn_id": txn_id,
            "store_id": store_id,
            "sku_id": sku_id,
            "qty": int(qty),
            "price": float(price),
            "currency": currency,
            "txn_ts": txn_ts,
            "channel": channel,
            "customer_id": customer_id,
        }

        print("Sending txn:", txn_id)
        r = requests.post(INGEST_URL, json=event)
        print("Status:", r.status_code, r.text)

        count += 1
        if count >= 10:  # only 10 for test
            break

        time.sleep(SLEEP_SECONDS)

    conn.close()
    print("Finished replay, total events:", count)

if __name__ == "__main__":
    main()
