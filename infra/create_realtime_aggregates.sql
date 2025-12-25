CREATE TABLE IF NOT EXISTS realtime_aggregates (
    store_id          VARCHAR(32) NOT NULL,
    agg_date          DATE NOT NULL,
    sku_id            VARCHAR(64),
    total_qty         INTEGER NOT NULL,
    total_sales       NUMERIC(12,2) NOT NULL,
    transactions_cnt  INTEGER NOT NULL,
    avg_basket_value  NUMERIC(12,2),
    PRIMARY KEY (store_id, agg_date, sku_id)
);
