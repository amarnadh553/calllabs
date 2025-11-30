from calllabs.config.constants import SCHEMA, TESTS_TABLE, CATEGORIES_TABLE, PACKAGES_TABLE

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
        created_at, created_by, updated_at, updated_by
    ) VALUES (
        :test_name, :test_code, :test_type, :test_category, :test_alias,
        :test_description, :test_instructions, :sample_type, :report_time,
        :fasting_required, :gender_applicability, :age_restriction,
        :test_striked_price, :test_discount, :final_price, TRUE,
        CURRENT_TIMESTAMP, :created_by, CURRENT_TIMESTAMP, :updated_by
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
    """,

    "get_tests_by_category": """
        SELECT 
            test_uid,
            test_name,
            test_code,
            test_type,
            test_alias,
            test_category,
            test_description,
            test_instructions,
            test_discount,
            test_striked_price,
            final_price,
            sample_type,
            report_time,
            fasting_required,
            gender_applicability,
            age_restriction,
            is_active,
            created_at,
            updated_at
        FROM tests
        WHERE category_uid = :category_uid;
    """,
    "get_all_tests": """
        SELECT 
            test_uid,
            test_name,
            test_code,
            test_type,
            test_alias,
            test_category,
            test_description,
            test_instructions,
            test_discount,
            test_striked_price,
            final_price,
            sample_type,
            report_time,
            fasting_required,
            gender_applicability,
            age_restriction,
            is_active
        FROM metadata.tests
        WHERE is_active = TRUE
        ORDER BY test_uid ASC
        LIMIT :limit OFFSET :offset;
    """,

    "get_tests_by_codes": """
        SELECT 
            test_uid,
            test_name,
            test_code,
            test_type,
            test_alias,
            test_category,
            test_description,
            test_instructions,
            test_discount,
            test_striked_price,
            final_price,
            sample_type,
            report_time,
            fasting_required,
            gender_applicability,
            age_restriction,
            is_active
        FROM metadata.tests
        WHERE test_code = ANY(:test_codes);
    """
}


CATEGORIES_QUERIES = {
    "check_existing": """
        SELECT category_name, category_code
        FROM metadata.categories
        WHERE category_code = :category_code OR category_name = :category_name;
    """,

    "create_category": """
        INSERT INTO metadata.categories (
            category_name,
            category_code,
            category_type,
            category_alias,
            category_description,
            category_instructions,
            category_discount,
            category_striked_price,
            final_price,
            sample_type,
            report_time,
            fasting_required,
            is_active,
            child_tests,
            created_at,
            created_by,
            updated_at,
            updated_by
        ) VALUES (
            :category_name,
            :category_code,
            :category_type,
            :category_alias,
            :category_description,
            :category_instructions,
            COALESCE(:category_discount, 0.0),
            :category_striked_price,
            :final_price,
            :sample_type,
            :report_time,
            COALESCE(:fasting_required, FALSE),
            COALESCE(:is_active, TRUE),
            :child_tests,
            CURRENT_TIMESTAMP,
            :created_by,
            CURRENT_TIMESTAMP,
            :updated_by
        )
        RETURNING *;
    """,

    "get_all_categories": """
        SELECT * FROM metadata.categories
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset;
    """,
     "count_categories": """
        SELECT COUNT(*) FROM metadata.categories;
    """,

    "get_category_by_code": """
        SELECT * FROM metadata.categories
        WHERE category_code = :category_code;
    """,

    "update_category_by_code": """
        UPDATE metadata.categories
        SET
            category_name = COALESCE(:category_name, category_name),
            category_type = COALESCE(:category_type, category_type),
            category_alias = COALESCE(:category_alias, category_alias),
            category_description = COALESCE(:category_description, category_description),
            category_instructions = COALESCE(:category_instructions, category_instructions),
            category_discount = COALESCE(:category_discount, category_discount),
            category_striked_price = COALESCE(:category_striked_price, category_striked_price),
            final_price = COALESCE(:final_price, final_price),
            sample_type = COALESCE(:sample_type, sample_type),
            report_time = COALESCE(:report_time, report_time),
            fasting_required = COALESCE(:fasting_required, fasting_required),
            is_active = COALESCE(:is_active, is_active),
            child_tests = COALESCE(:child_tests, child_tests),
            updated_at = CURRENT_TIMESTAMP,
            updated_by = :updated_by
        WHERE category_code = :category_code
        RETURNING *;
    """,

    "delete_category_by_code": """
        DELETE FROM metadata.categories
        WHERE category_code = :category_code
        RETURNING category_code;
    """,
    "get_categories_by_package": """
    SELECT 
        c.*
    FROM metadata.categories c
    JOIN metadata.package_category_map pcm ON pcm.category_uid = c.category_uid
    WHERE pcm.package_uid = :package_uid;
"""
}


PACKAGE_QUERIES = {
    "check_existing": """
        SELECT package_name, package_code
        FROM metadata.packages
        WHERE package_code = :package_code OR package_name = :package_name;
    """,

    "create_package": """
        INSERT INTO metadata.packages (
            package_name,
            package_code,
            package_type,
            package_alias,
            package_description,
            package_instructions,
            package_discount,
            package_striked_price,
            final_price,
            sample_type,
            report_time,
            fasting_required,
            is_active,
            child_categories,
            created_at,
            created_by,
            updated_at,
            updated_by
        ) VALUES (
            :package_name,
            :package_code,
            :package_type,
            :package_alias,
            :package_description,
            :package_instructions,
            COALESCE(:package_discount, 0.0),
            :package_striked_price,
            :final_price,
            :sample_type,
            :report_time,
            COALESCE(:fasting_required, FALSE),
            COALESCE(:is_active, TRUE),
            :child_categories,
            CURRENT_TIMESTAMP,
            :created_by,
            CURRENT_TIMESTAMP,
            :updated_by
        )
        RETURNING *;
    """,

    "count_packages": """
        SELECT COUNT(*) FROM metadata.packages;
    """,

    "get_all_packages": """
        SELECT * FROM metadata.packages
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset;
    """,

    "get_package_by_code": """
        SELECT * FROM metadata.packages
        WHERE package_code = :package_code;
    """,

    "update_package_by_code": """
        UPDATE metadata.packages
        SET
            package_name = COALESCE(:package_name, package_name),
            package_type = COALESCE(:package_type, package_type),
            package_alias = COALESCE(:package_alias, package_alias),
            package_description = COALESCE(:package_description, package_description),
            package_instructions = COALESCE(:package_instructions, package_instructions),
            package_discount = COALESCE(:package_discount, package_discount),
            package_striked_price = COALESCE(:package_striked_price, package_striked_price),
            final_price = COALESCE(:final_price, final_price),
            sample_type = COALESCE(:sample_type, sample_type),
            report_time = COALESCE(:report_time, report_time),
            fasting_required = COALESCE(:fasting_required, fasting_required),
            is_active = COALESCE(:is_active, is_active),
            child_categories = COALESCE(:child_categories, child_categories),
            updated_at = CURRENT_TIMESTAMP,
            updated_by = :updated_by
        WHERE package_code = :package_code
        RETURNING *;
    """,

    "delete_package_by_code": """
        DELETE FROM metadata.packages
        WHERE package_code = :package_code
        RETURNING package_code;
    """
}



CART_QUERIES = {
    "insert_or_update_cart": """
         INSERT INTO metadata.cart (
        username,
        test_codes,
        category_codes,
        package_codes,
        created_by,
        updated_by
    )
    VALUES (
        :username,
        COALESCE(CAST(:test_codes AS jsonb), '[]'::jsonb),
        COALESCE(CAST(:category_codes AS jsonb), '[]'::jsonb),
        COALESCE(CAST(:package_codes AS jsonb), '[]'::jsonb),
        :created_by,
        :updated_by
    )
    ON CONFLICT (username)
    DO UPDATE SET
        test_codes = (
            SELECT jsonb_agg(DISTINCT elem)
            FROM jsonb_array_elements(COALESCE(metadata.cart.test_codes, '[]'::jsonb) || EXCLUDED.test_codes) AS elem
        ),
        category_codes = (
            SELECT jsonb_agg(DISTINCT elem)
            FROM jsonb_array_elements(COALESCE(metadata.cart.category_codes, '[]'::jsonb) || EXCLUDED.category_codes) AS elem
        ),
        package_codes = (
            SELECT jsonb_agg(DISTINCT elem)
            FROM jsonb_array_elements(COALESCE(metadata.cart.package_codes, '[]'::jsonb) || EXCLUDED.package_codes) AS elem
        ),
        updated_by = EXCLUDED.updated_by,
        updated_at = CURRENT_TIMESTAMP
    RETURNING *;
    """,


    "clear_cart": """
        DELETE FROM metadata.cart
        WHERE username = :username;
    """,
    "get_cart_with_user": """
    SELECT 
        c.cart_uid,
        c.username,
        u.first_name,
        u.last_name,
        u.email,
        u.phone_number,
        c.test_codes,
        c.category_codes,
        c.package_codes
    FROM metadata.cart AS c
    JOIN metadata.users AS u 
        ON c.username = u.username
    WHERE c.username = :username;
"""
}


