-- CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME} (
--     usage_uid SERIAL PRIMARY KEY,
--     coupon_uid INTEGER NOT NULL REFERENCES {SCHEMA}.{TABLE_NAME}(coupon_uid) ON DELETE CASCADE,
--     username VARCHAR NOT NULL REFERENCES {SCHEMA}.{FOREIGN_KEY_TABLE}(username) ON DELETE CASCADE,
--     order_number VARCHAR(20) NOT NULL,
--     discount_given NUMERIC(10, 2) NOT NULL DEFAULT 0,
--     used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
--     CONSTRAINT unique_coupon_order UNIQUE (coupon_uid, order_number)
-- );

CREATE TABLE IF NOT EXISTS {SCHEMA}.{USAGE_TABLE} (
    usage_uid SERIAL PRIMARY KEY,
    coupon_uid INTEGER NOT NULL 
        REFERENCES {SCHEMA}.{TABLE_NAME}(coupon_uid) ON DELETE CASCADE,
    username VARCHAR NOT NULL 
        REFERENCES {SCHEMA}.{FOREIGN_KEY_TABLE}(username) ON DELETE CASCADE,
    order_number VARCHAR(20) NOT NULL,
    discount_given NUMERIC(10, 2) NOT NULL DEFAULT 0,
    used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_coupon_order UNIQUE (coupon_uid, order_number)
);