CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME}
(
    cart_uid SERIAL PRIMARY KEY,
    username VARCHAR NOT NULL,
    test_codes JSONB DEFAULT '[]',
    category_codes JSONB DEFAULT '[]',
    package_codes JSONB DEFAULT '[]',
    created_by VARCHAR NOT NULL,
    updated_by VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT cart_username_fkey FOREIGN KEY (username)
        REFERENCES {SCHEMA}.users (username)
        ON UPDATE NO ACTION
        ON DELETE CASCADE
);
