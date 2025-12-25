import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("data/retail.db")
OUT_CSV = Path("data/powerbi_snapshot.csv")

def main():
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT
            txn_id,
            store_id,
            sku_id,
            qty,
            price,
            currency,
            txn_ts,
            channel,
            customer_id
        FROM raw_transactions
        ORDER BY txn_ts
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    OUT_CSV.parent.mkdir(exist_ok=True)
    df.to_csv(OUT_CSV, index=False)
    print(f"Wrote {len(df)} rows to {OUT_CSV}")

if __name__ == "__main__":
    main()
