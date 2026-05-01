
CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME} (
    item_uid     SERIAL PRIMARY KEY,
    order_uid    INTEGER NOT NULL REFERENCES {SCHEMA}.{FOREIGN_KEY_TABLE}(order_uid) ON DELETE CASCADE,
    item_type    VARCHAR(20) NOT NULL CHECK (item_type IN ('test','category','package')),
    item_code    VARCHAR(100) NOT NULL,
    item_name    VARCHAR(255) NOT NULL,
    unit_price   NUMERIC(10,2) NOT NULL,
    discount     NUMERIC(10,2) NOT NULL DEFAULT 0,
    final_price  NUMERIC(10,2) NOT NULL,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);