CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME} (
    package_uid SERIAL PRIMARY KEY,
    package_name VARCHAR NOT NULL,
    package_code VARCHAR,
    package_type VARCHAR,
    package_alias VARCHAR,
    package_description VARCHAR(1000),
    package_instructions VARCHAR(500),
    package_discount NUMERIC DEFAULT 0.0,
    package_striked_price NUMERIC NOT NULL,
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