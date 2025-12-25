-- Raw transactions table
CREATE TABLE IF NOT EXISTS raw_transactions (
    txn_id        VARCHAR(64) PRIMARY KEY,
    store_id      VARCHAR(32) NOT NULL,
    sku_id        VARCHAR(64) NOT NULL,
    qty           INTEGER NOT NULL,
    price         NUMERIC(10,2) NOT NULL,
    currency      VARCHAR(8) DEFAULT 'INR',
    txn_ts        TIMESTAMPTZ NOT NULL,
    channel       VARCHAR(32) NOT NULL,
    customer_id   VARCHAR(64),
    promo_id      VARCHAR(64)
);

-- Realtime aggregates (e.g., per minute)
CREATE TABLE IF NOT EXISTS realtime_aggregates (
    store_id          VARCHAR(32) NOT NULL,
    sku_id            VARCHAR(64) NOT NULL,
    window_start      TIMESTAMPTZ NOT NULL,
    window_end        TIMESTAMPTZ NOT NULL,
    total_qty         INTEGER NOT NULL,
    total_sales       NUMERIC(12,2) NOT NULL,
    transactions_cnt  INTEGER NOT NULL,
    avg_basket_value  NUMERIC(12,2),
    PRIMARY KEY (store_id, sku_id, window_start)
);

-- SKU master data
CREATE TABLE IF NOT EXISTS sku_master (
    sku_id          VARCHAR(64) PRIMARY KEY,
    sku_name        VARCHAR(255) NOT NULL,
    category        VARCHAR(128),
    cost_price      NUMERIC(10,2),
    reorder_point   INTEGER,
    lead_time_days  INTEGER,
    shelf_life_days INTEGER
);

-- Forecasts table
CREATE TABLE IF NOT EXISTS forecasts (
    model_run_id   VARCHAR(64) NOT NULL,
    store_id       VARCHAR(32) NOT NULL,
    sku_id         VARCHAR(64) NOT NULL,
    forecast_ts    TIMESTAMPTZ NOT NULL,
    horizon        INTEGER NOT NULL,
    predicted_qty  NUMERIC(12,2) NOT NULL,
    lower_ci       NUMERIC(12,2),
    upper_ci       NUMERIC(12,2),
    model_version  VARCHAR(32),
    PRIMARY KEY (model_run_id, store_id, sku_id, forecast_ts, horizon)
);
