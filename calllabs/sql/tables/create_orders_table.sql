CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME} (
    order_uid        SERIAL PRIMARY KEY,
    order_number     VARCHAR(20) UNIQUE NOT NULL,
    username         VARCHAR NOT NULL REFERENCES {SCHEMA}.{FOREIGN_KEY_TABLE}(username) ON DELETE RESTRICT,
    collection_type  VARCHAR(10) NOT NULL DEFAULT 'home'   CHECK (collection_type IN ('home','walkin')),
    appointment_date DATE,
    address_line1    VARCHAR(255),
    address_line2    VARCHAR(255),
    city             VARCHAR(100),
    state            VARCHAR(100),
    pincode          VARCHAR(10),
    landmark         VARCHAR(255),
    slot_label       VARCHAR(100),
    slot_start_time  TIME,
    slot_end_time    TIME,
    subtotal         NUMERIC(10,2) NOT NULL DEFAULT 0,
    discount_amount  NUMERIC(10,2) NOT NULL DEFAULT 0,
    total_amount     NUMERIC(10,2) NOT NULL DEFAULT 0,
    coupon_code      VARCHAR(50),
    notes            TEXT,
    order_status     VARCHAR(20) NOT NULL DEFAULT 'pending'
                         CHECK (order_status IN ('pending','confirmed','sample_collected','in_progress','completed','cancelled','refunded')),
    payment_status   VARCHAR(20) NOT NULL DEFAULT 'pending'
                         CHECK (payment_status IN ('pending','paid','failed','refunded')),
    payment_method   VARCHAR(20) NOT NULL DEFAULT 'online'
                         CHECK (payment_method IN ('online','cod')),
    payment_reference VARCHAR(255),
    created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by       VARCHAR,
    updated_by       VARCHAR
);
