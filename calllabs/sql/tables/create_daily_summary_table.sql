-- Reports module does not require its own table.
-- All data is computed from metadata.orders and metadata.order_items.
-- Run this file only if you want a pre-computed daily_summary cache table
-- (optional — the service works without it).

CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME} (
    summary_uid     SERIAL PRIMARY KEY,
    summary_date    DATE NOT NULL UNIQUE,
    total_orders    INTEGER NOT NULL DEFAULT 0,
    confirmed_orders    INTEGER NOT NULL DEFAULT 0,
    completed_orders    INTEGER NOT NULL DEFAULT 0,
    cancelled_orders    INTEGER NOT NULL DEFAULT 0,
    total_revenue   NUMERIC(12, 2) NOT NULL DEFAULT 0,
    total_discount  NUMERIC(12, 2) NOT NULL DEFAULT 0,
    home_collection_count   INTEGER NOT NULL DEFAULT 0,
    walkin_count            INTEGER NOT NULL DEFAULT 0,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);