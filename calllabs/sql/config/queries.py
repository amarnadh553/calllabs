TEST_QUERIES = {
    "get_tests": """
                    SELECT * FROM metadata.tests ORDER BY created_at DESC LIMIT :limit OFFSET :offset;
                """,

    "count_tests": """
                    SELECT COUNT(*) FROM metadata.tests;
                   """,

    "check_existing": """
                        SELECT * FROM metadata.tests WHERE test_code = :test_code OR test_name = :test_name;
                    """,

    "create_test": """
        INSERT INTO metadata.tests (
            test_name, test_code, test_type, test_category, test_alias, 
            test_description, test_instructions, sample_type, report_time, 
            fasting_required, gender_applicability, age_restriction, 
            test_striked_price, test_discount, final_price, is_active, 
            created_at, updated_at, updated_by
        ) VALUES (
            :test_name, :test_code, :test_type, :test_category, :test_alias,
            :test_description, :test_instructions, :sample_type, :report_time,
            :fasting_required, :gender_applicability, :age_restriction,
            :test_striked_price, :test_discount, :final_price, TRUE,
            CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, :updated_by
        )
        RETURNING *;
    """,

    "get_test_by_code": """
        SELECT * FROM metadata.tests
        WHERE test_code = :test_code;
        """,

    "update_test_by_code": """
        UPDATE metadata.tests
        SET 
            test_name = COALESCE(:test_name, test_name),
            test_type = COALESCE(:test_type, test_type),
            test_category = COALESCE(:test_category, test_category),
            test_alias = COALESCE(:test_alias, test_alias),
            test_description = COALESCE(:test_description, test_description),
            test_instructions = COALESCE(:test_instructions, test_instructions),
            sample_type = COALESCE(:sample_type, sample_type),
            report_time = COALESCE(:report_time, report_time),
            fasting_required = COALESCE(:fasting_required, fasting_required),
            gender_applicability = COALESCE(:gender_applicability, gender_applicability),
            age_restriction = COALESCE(:age_restriction, age_restriction),
            test_striked_price = COALESCE(:test_striked_price, test_striked_price),
            test_discount = COALESCE(:test_discount, test_discount),
            final_price = COALESCE(:final_price, final_price),
            is_active = COALESCE(:is_active, is_active),
            updated_at = CURRENT_TIMESTAMP,
            updated_by = :updated_by
        WHERE test_code = :test_code
        RETURNING *;
    """,

    "delete_test_by_code": """
        DELETE FROM metadata.tests 
        WHERE test_code = :test_code
        RETURNING *;
    """
}
