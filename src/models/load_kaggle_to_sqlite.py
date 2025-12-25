import pandas as pd
import sqlite3
from pathlib import Path

CSV_FILES = [
    "data/online_retail_09_10.csv",
    "data/online_retail_10_11.csv",
]

DB_PATH = Path("data/retail.db")

def load_one_csv(path: str) -> int:
    print(f"Loading {path} ...")
    df = pd.read_csv(path)

    df = df.rename(
        columns={
            "InvoiceNo": "txn_id",
            "StockCode": "sku_id",
            "Quantity": "qty",
            "UnitPrice": "price",
            "InvoiceDate": "txn_ts",
            "CustomerID": "customer_id",
            "Country": "country",
        }
    )

    df["store_id"] = df["country"].astype(str)
    df = df[["txn_id", "store_id", "sku_id", "qty", "price", "txn_ts", "customer_id"]]

    index_as_str = df.index.astype(str).to_series(index=df.index)
    df["txn_id"] = df["txn_id"].fillna(index_as_str)

    df["channel"] = "online"
    df["currency"] = "GBP"

    df["txn_ts"] = pd.to_datetime(df["txn_ts"], errors="coerce")
    df = df.dropna(subset=["txn_ts", "sku_id"])

    df["qty"] = df["qty"].astype(int)
    df["price"] = df["price"].astype(float)

    df["txn_ts"] = df["txn_ts"].astype(str)

    records = df[
        [
            "txn_id",
            "store_id",
            "sku_id",
            "qty",
            "price",
            "currency",
            "txn_ts",
            "channel",
            "customer_id",
        ]
    ].values.tolist()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executemany(
        """
        INSERT OR IGNORE INTO raw_transactions
        (txn_id, store_id, sku_id, qty, price, currency, txn_ts, channel, customer_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        records,
    )
    conn.commit()
    conn.close()

    print(f"Inserted {len(records)} rows from {path}")
    return len(records)

def main():
    total = 0
    for path in CSV_FILES:
        total += load_one_csv(path)
    print(f"Total inserted: {total} rows")

if __name__ == "__main__":
    main()
