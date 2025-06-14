CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE_NAME}
(
    user_uid character varying COLLATE pg_catalog."default" NOT NULL,
    otp character varying COLLATE pg_catalog."default" NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT user_otp_pkey PRIMARY KEY (user_uid),
    CONSTRAINT user_otp_user_uid_fkey FOREIGN KEY (user_uid)
        REFERENCES {SCHEMA}.{FOREIGN_KEY_TABLE} (uid) MATCH SIMPLE
        ON UPDATE NO ACTION
        ON DELETE CASCADE
)
