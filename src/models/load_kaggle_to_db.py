import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch

CSV_FILES = [
    "data/online_retail_09_10.csv",
    "data/online_retail_10_11.csv",
]

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "retaildb",
    "user": "retail_user",
    "password": "retail_pass",
}

def load_one_csv(path: str) -> int:
    print(f"Loading {path} ...")
    df = pd.read_csv(path)

    # Use your actual column names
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

    # Create a string Series from the index for missing txn_id
    index_as_str = df.index.astype(str).to_series(index=df.index)
    df["txn_id"] = df["txn_id"].fillna(index_as_str)
    df["channel"] = "online"
    df["currency"] = "GBP"  # online UK retail data [web:90]

    df["txn_ts"] = pd.to_datetime(df["txn_ts"], errors="coerce")  # timestamp parsing [web:71]
    df = df.dropna(subset=["txn_ts", "sku_id"])

    df["qty"] = df["qty"].astype(int)
    df["price"] = df["price"].astype(float)

    records = [
    (
        row.txn_id,
        row.store_id,
        row.sku_id,
        int(row.qty),
        float(row.price),
        row.currency,
        row.txn_ts,      # pandas Timestamp -> psycopg2 TIMESTAMPTZ [web:71]
        row.channel,
        row.customer_id,
    )
    for row in df.itertuples(index=False)
]


    insert_sql = """
        INSERT INTO raw_transactions
        (txn_id, store_id, sku_id, qty, price, currency, txn_ts, channel, customer_id, promo_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NULL)
        ON CONFLICT (txn_id) DO NOTHING;
    """

    conn = psycopg2.connect(**DB_CONFIG)  # standard Postgres connection string [web:67]
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            execute_batch(cur, insert_sql, records, page_size=5000)  # bulk insert [web:109]
        print(f"Inserted {len(records)} rows from {path}")
    finally:
        conn.close()

    return len(records)

def main():
    total = 0
    for path in CSV_FILES:
        total += load_one_csv(path)
    print(f"Total inserted: {total} rows")

if __name__ == "__main__":
    main()
