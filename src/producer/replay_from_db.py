import asyncio
import aiohttp
import asyncpg
from datetime import datetime
import time

DB_DSN = "postgresql://retail_user:retail_pass@localhost:5432/retaildb"
INGEST_URL = "http://127.0.0.1:8000/events"

BATCH_SIZE = 500      # rows per DB fetch
SLEEP_SECONDS = 0.1   # delay between events (controls speed)

async def fetch_events(conn, offset):
    rows = await conn.fetch(
        """
        SELECT txn_id, store_id, sku_id, qty, price, currency, txn_ts, channel, customer_id, promo_id
        FROM raw_transactions
        ORDER BY txn_ts
        OFFSET $1 LIMIT $2;
        """,
        offset,
        BATCH_SIZE,
    )
    return rows  # asyncpg returns Records [web:156]

async def main():
    conn = await asyncpg.connect(DB_DSN)
    session_timeout = aiohttp.ClientTimeout(total=60)
    async with aiohttp.ClientSession(timeout=session_timeout) as session:
        offset = 0
        sent = 0
        while True:
            rows = await fetch_events(conn, offset)
            if not rows:
                print("Finished replay.")
                break

            for r in rows:
                event = {
                    "txn_id": r["txn_id"],
                    "store_id": r["store_id"],
                    "sku_id": r["sku_id"],
                    "qty": int(r["qty"]),
                    "price": float(r["price"]),
                    "currency": r["currency"],
                    "txn_ts": r["txn_ts"].isoformat(),
                    "channel": r["channel"],
                    "customer_id": r["customer_id"],
                    "promo_id": r["promo_id"],
                }

                print("Sending txn_id", r["txn_id"])
                async with session.post(INGEST_URL, json=event) as resp:
                    if resp.status != 200:
                        txt = await resp.text()
                        print("Error:", resp.status, txt)

                sent += 1
                if sent % 1000 == 0:
                    print(f"Sent {sent} events...")
                time.sleep(SLEEP_SECONDS)  # simple throttling

            offset += BATCH_SIZE

    await conn.close()

if __name__ == "__main__":
    asyncio.run(main())
