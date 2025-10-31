CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME} (
    category_uid SERIAL PRIMARY KEY,
    category_name VARCHAR NOT NULL,
    category_code VARCHAR,
    category_type VARCHAR,
    category_alias VARCHAR,
    category_description VARCHAR(1000),
    category_instructions VARCHAR(500),
    category_discount NUMERIC DEFAULT 0.0,
    category_striked_price NUMERIC NOT NULL,
    final_price NUMERIC NOT NULL,
    sample_type VARCHAR,
    report_time VARCHAR,
    fasting_required BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    child_tests TEXT,  -- Comma-separated list of test_uids
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR,
    updated_by VARCHAR
);