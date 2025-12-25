import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="retaildb",
    user="retail_user",
    password="retail_pass",
)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM raw_transactions;")
rows = cur.fetchone()
print("raw_transactions row count:", rows[0])
cur.close()
conn.close()
