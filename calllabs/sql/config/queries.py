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


ORDER_QUERIES = {

    # ── Cart snapshot read ─────────────────────────────────────────────────────
    # Reads the cart + resolves full item details for tests, categories, packages.
    # Used inside checkout to build the order_items rows.
    "get_cart_for_checkout": """
        SELECT
            c.test_codes,
            c.category_codes,
            c.package_codes
        FROM metadata.cart AS c
        WHERE c.username = :username;
    """,

    "get_tests_by_codes": """
        SELECT test_code, test_name, test_striked_price, final_price
        FROM metadata.tests
        WHERE test_code = ANY(:codes) AND is_active = TRUE;
    """,

    "get_categories_by_codes": """
        SELECT category_code, category_name, category_striked_price, final_price
        FROM metadata.categories
        WHERE category_code = ANY(:codes) AND is_active = TRUE;
    """,

    "get_packages_by_codes": """
        SELECT package_code, package_name, package_striked_price, final_price
        FROM metadata.packages
        WHERE package_code = ANY(:codes) AND is_active = TRUE;
    """,

    # ── Order insert ───────────────────────────────────────────────────────────
    "create_order": """
        INSERT INTO metadata.orders (
            order_number,
            username,
            collection_type,
            appointment_date,
            address_line1,
            address_line2,
            city,
            state,
            pincode,
            landmark,
            slot_label,
            slot_start_time,
            slot_end_time,
            subtotal,
            discount_amount,
            total_amount,
            coupon_code,
            notes,
            payment_method,
            order_status,
            payment_status,
            created_by,
            updated_by
        ) VALUES (
            :order_number,
            :username,
            :collection_type,
            :appointment_date,
            :address_line1,
            :address_line2,
            :city,
            :state,
            :pincode,
            :landmark,
            :slot_label,
            :slot_start_time,
            :slot_end_time,
            :subtotal,
            :discount_amount,
            :total_amount,
            :coupon_code,
            :notes,
            :payment_method,
            'pending',
            'pending',
            :created_by,
            :updated_by
        )
        RETURNING *;
    """,

    # ── Order items insert ─────────────────────────────────────────────────────
    "create_order_item": """
        INSERT INTO metadata.order_items (
            order_uid,
            item_type,
            item_code,
            item_name,
            unit_price,
            discount,
            final_price
        ) VALUES (
            :order_uid,
            :item_type,
            :item_code,
            :item_name,
            :unit_price,
            :discount,
            :final_price
        )
        RETURNING *;
    """,

    # ── Clear cart after checkout ──────────────────────────────────────────────
    "clear_cart_after_checkout": """
        DELETE FROM metadata.cart
        WHERE username = :username;
    """,

    # ── Fetch orders ───────────────────────────────────────────────────────────
    "get_my_orders": """
        SELECT
            order_uid,
            order_number,
            collection_type,
            appointment_date,
            total_amount,
            order_status,
            payment_status,
            payment_method,
            created_at
        FROM metadata.orders
        WHERE username = :username
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset;
    """,

    "count_my_orders": """
        SELECT COUNT(*) FROM metadata.orders
        WHERE username = :username;
    """,

    "get_order_by_number": """
        SELECT * FROM metadata.orders
        WHERE order_number = :order_number AND username = :username;
    """,

    "get_order_items": """
        SELECT * FROM metadata.order_items
        WHERE order_uid = :order_uid
        ORDER BY item_uid;
    """,

    # ── Admin ──────────────────────────────────────────────────────────────────
    "get_all_orders": """
        SELECT
            o.order_uid,
            o.order_number,
            o.username,
            u.first_name,
            u.last_name,
            u.phone_number,
            o.collection_type,
            o.appointment_date,
            o.total_amount,
            o.order_status,
            o.payment_status,
            o.created_at
        FROM metadata.orders AS o
        JOIN metadata.users AS u ON o.username = u.username
        ORDER BY o.created_at DESC
        LIMIT :limit OFFSET :offset;
    """,

    "count_all_orders": """
        SELECT COUNT(*) FROM metadata.orders;
    """,

    "get_order_by_number_admin": """
        SELECT
            o.*,
            u.first_name,
            u.last_name,
            u.email,
            u.phone_number
        FROM metadata.orders AS o
        JOIN metadata.users AS u ON o.username = u.username
        WHERE o.order_number = :order_number;
    """,

    # ── Status / payment updates ───────────────────────────────────────────────
    "update_order_status": """
        UPDATE metadata.orders
        SET
            order_status = :order_status,
            updated_by   = :updated_by,
            updated_at   = CURRENT_TIMESTAMP
        WHERE order_number = :order_number
        RETURNING *;
    """,

    "update_payment_status": """
        UPDATE metadata.orders
        SET
            payment_status    = :payment_status,
            payment_reference = COALESCE(:payment_reference, payment_reference),
            updated_by        = :updated_by,
            updated_at        = CURRENT_TIMESTAMP
        WHERE order_number = :order_number AND username = :username
        RETURNING *;
    """,

    "cancel_order": """
        UPDATE metadata.orders
        SET
            order_status = 'cancelled',
            updated_by   = :username,
            updated_at   = CURRENT_TIMESTAMP
        WHERE order_number = :order_number
          AND username     = :username
          AND order_status IN ('pending', 'confirmed')
        RETURNING *;
    """,
}

REPORT_QUERIES = {

    # ── Overview KPI card (single row) ────────────────────────────────────────
    # Returns one row: total orders, revenue, discount saved, avg order value
    # Supports optional date range filter via :from_date / :to_date
    "get_overview": """
        SELECT
            COUNT(*)                                        AS total_orders,
            COUNT(*) FILTER (WHERE order_status = 'pending')        AS pending_orders,
            COUNT(*) FILTER (WHERE order_status = 'confirmed')      AS confirmed_orders,
            COUNT(*) FILTER (WHERE order_status = 'sample_collected') AS sample_collected_orders,
            COUNT(*) FILTER (WHERE order_status = 'in_progress')    AS in_progress_orders,
            COUNT(*) FILTER (WHERE order_status = 'completed')      AS completed_orders,
            COUNT(*) FILTER (WHERE order_status = 'cancelled')      AS cancelled_orders,
            COUNT(*) FILTER (WHERE order_status = 'refunded')       AS refunded_orders,
            COALESCE(SUM(total_amount)  FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS total_revenue,
            COALESCE(SUM(discount_amount) FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS total_discount,
            COALESCE(AVG(total_amount)  FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS avg_order_value,
            COUNT(*) FILTER (WHERE collection_type = 'home')        AS home_collection_count,
            COUNT(*) FILTER (WHERE collection_type = 'walkin')      AS walkin_count,
            COUNT(*) FILTER (WHERE payment_status = 'paid')         AS paid_orders,
            COUNT(*) FILTER (WHERE payment_status = 'pending')      AS payment_pending_orders,
            COUNT(*) FILTER (WHERE payment_method  = 'online')      AS online_payment_count,
            COUNT(*) FILTER (WHERE payment_method  = 'cod')         AS cod_count
        FROM metadata.orders
        WHERE
            (:from_date IS NULL OR DATE(created_at) >= :from_date)
            AND
            (:to_date IS NULL OR DATE(created_at) <= :to_date);
    """,

    # ── Daily orders trend (last N days) ──────────────────────────────────────
    # Used for line / bar chart on dashboard
    "get_daily_trend": """
        SELECT
            DATE(created_at)                                AS order_date,
            COUNT(*)                                        AS total_orders,
            COUNT(*) FILTER (WHERE order_status = 'completed')  AS completed_orders,
            COUNT(*) FILTER (WHERE order_status = 'cancelled')  AS cancelled_orders,
            COALESCE(SUM(total_amount) FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS revenue
        FROM metadata.orders
        WHERE created_at >= NOW() - INTERVAL ':days days'
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at) ASC;
    """,

    # Parameterised version (avoids INTERVAL formatting issues with SQLAlchemy)
    "get_daily_trend_param": """
        SELECT
            DATE(created_at)                                AS order_date,
            COUNT(*)                                        AS total_orders,
            COUNT(*) FILTER (WHERE order_status = 'completed')  AS completed_orders,
            COUNT(*) FILTER (WHERE order_status = 'cancelled')  AS cancelled_orders,
            COALESCE(SUM(total_amount) FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS revenue
        FROM metadata.orders
        WHERE created_at >= CURRENT_DATE - :days * INTERVAL '1 day'
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at) ASC;
    """,

    # ── Top tests by booking frequency ────────────────────────────────────────
    "get_top_tests": """
        SELECT
    oi.item_code,
    oi.item_name,
    oi.item_type,
    COUNT(*) AS booking_count,
    COALESCE(SUM(oi.final_price), 0) AS total_revenue,
    COALESCE(AVG(oi.final_price), 0) AS avg_price
FROM metadata.order_items AS oi
JOIN metadata.orders AS o ON oi.order_uid = o.order_uid
WHERE o.order_status NOT IN ('cancelled', 'refunded')
  AND (:item_type IS NULL OR oi.item_type = :item_type)

  AND (:from_date IS NULL OR o.created_at >= :from_date)

  AND (
        :to_date IS NULL
        OR o.created_at < (CAST(:to_date AS TIMESTAMP) + INTERVAL '1 day')
      )

GROUP BY oi.item_code, oi.item_name, oi.item_type
ORDER BY booking_count DESC
LIMIT :limit;
    """,

    # ── Revenue by collection type breakdown ──────────────────────────────────
    "get_revenue_by_collection_type": """
        SELECT
            collection_type,
            COUNT(*) AS order_count,
            COALESCE(SUM(total_amount), 0) AS revenue,
            COALESCE(AVG(total_amount), 0) AS avg_order_value
        FROM metadata.orders
        WHERE order_status NOT IN ('cancelled', 'refunded')
        AND (:from_date IS NULL OR DATE(created_at) >= CAST(:from_date AS DATE))
        AND (:to_date IS NULL   OR DATE(created_at) <= CAST(:to_date AS DATE))
        GROUP BY collection_type;
    """,

    # ── Revenue by payment method ──────────────────────────────────────────────
    "get_revenue_by_payment_method": """
        SELECT
    payment_method,
    COUNT(*) AS order_count,
    COALESCE(SUM(total_amount), 0) AS revenue
FROM metadata.orders
WHERE order_status NOT IN ('cancelled', 'refunded')
  AND (:from_date IS NULL OR DATE(created_at) >= CAST(:from_date AS DATE))
  AND (:to_date IS NULL   OR DATE(created_at) <= CAST(:to_date AS DATE))
GROUP BY payment_method;
    """,

    # ── Monthly revenue trend (last 12 months) ─────────────────────────────────
    "get_monthly_trend": """
        SELECT
            TO_CHAR(DATE_TRUNC('month', created_at), 'YYYY-MM')    AS month,
            COUNT(*)                                                AS total_orders,
            COUNT(*) FILTER (WHERE order_status = 'completed')     AS completed_orders,
            COALESCE(SUM(total_amount) FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS revenue
        FROM metadata.orders
        WHERE created_at >= NOW() - INTERVAL '12 months'
        GROUP BY DATE_TRUNC('month', created_at)
        ORDER BY DATE_TRUNC('month', created_at) ASC;
    """,

    # ── Recent orders (for admin live feed) ───────────────────────────────────
    "get_recent_orders": """
        SELECT
            o.order_uid,
            o.order_number,
            o.username,
            u.first_name,
            u.last_name,
            o.collection_type,
            o.total_amount,
            o.order_status,
            o.payment_status,
            o.created_at
        FROM metadata.orders AS o
        JOIN metadata.users AS u ON o.username = u.username
        ORDER BY o.created_at DESC
        LIMIT :limit;
    """,

    # ── Orders count by status (for pie / donut chart) ────────────────────────
    "get_status_distribution": """
        SELECT
            order_status,
            COUNT(*) AS order_count,
            ROUND(
                COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (), 0),
                2
            ) AS percentage
        FROM metadata.orders
        WHERE
            (:from_date IS NULL OR created_at >= :from_date)
            AND (
                :to_date IS NULL
                OR created_at < (CAST(:to_date AS TIMESTAMP) + INTERVAL '1 day')
            )
        GROUP BY order_status
        ORDER BY order_count DESC;
    """,

    # ── Slot popularity (which time slots get booked most) ────────────────────
    "get_slot_popularity": """
        SELECT
            slot_label,
            COUNT(*) AS booking_count,
            COALESCE(SUM(total_amount), 0) AS revenue
        FROM metadata.orders
        WHERE collection_type = 'home'
        AND slot_label IS NOT NULL
        AND order_status NOT IN ('cancelled', 'refunded')
        AND (:from_date IS NULL OR created_at >= :from_date)
        AND (
                :to_date IS NULL
                OR created_at < (CAST(:to_date AS TIMESTAMP) + INTERVAL '1 day')
            )
        GROUP BY slot_label
        ORDER BY booking_count DESC;
    """,

    # ── User-facing: personal order summary ───────────────────────────────────
    "get_my_order_summary": """
        SELECT
            COUNT(*)                                        AS total_orders,
            COUNT(*) FILTER (WHERE order_status = 'completed')  AS completed_orders,
            COUNT(*) FILTER (WHERE order_status = 'pending')    AS pending_orders,
            COUNT(*) FILTER (WHERE order_status = 'cancelled')  AS cancelled_orders,
            COALESCE(SUM(total_amount)  FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS total_spent,
            COALESCE(SUM(discount_amount) FILTER (WHERE order_status NOT IN ('cancelled','refunded')), 0) AS total_saved,
            MAX(created_at)                                 AS last_order_at
        FROM metadata.orders
        WHERE username = :username;
    """,

    # ── User-facing: most booked tests by this user ───────────────────────────
    "get_my_top_tests": """
        SELECT
            oi.item_code,
            oi.item_name,
            oi.item_type,
            COUNT(*)                                        AS booking_count,
            COALESCE(SUM(oi.final_price), 0)               AS total_spent
        FROM metadata.order_items AS oi
        JOIN metadata.orders AS o ON oi.order_uid = o.order_uid
        WHERE o.username = :username
          AND o.order_status NOT IN ('cancelled', 'refunded')
        GROUP BY oi.item_code, oi.item_name, oi.item_type
        ORDER BY booking_count DESC
        LIMIT 5;
    """,
}


COUPON_QUERIES = {

    # ── Admin: check duplicate before create ───────────────────────────────────
    "check_existing": """
        SELECT coupon_uid, coupon_code FROM metadata.coupons
        WHERE coupon_code = :coupon_code;
    """,

    # ── Admin: create coupon ──────────────────────────────────────────────────
    "create_coupon": """
        INSERT INTO metadata.coupons (
            coupon_code,
            coupon_title,
            coupon_description,
            discount_type,
            discount_value,
            min_order_amount,
            max_discount_amount,
            max_uses,
            max_uses_per_user,
            valid_from,
            valid_until,
            is_active,
            applicable_to,
            created_by,
            updated_by
        ) VALUES (
            :coupon_code,
            :coupon_title,
            :coupon_description,
            :discount_type,
            :discount_value,
            :min_order_amount,
            :max_discount_amount,
            :max_uses,
            :max_uses_per_user,
            COALESCE(:valid_from, CURRENT_TIMESTAMP),
            :valid_until,
            TRUE,
            :applicable_to,
            :created_by,
            :updated_by
        )
        RETURNING *;
    """,

    # ── Admin: get all coupons paginated ──────────────────────────────────────
    "get_all_coupons": """
        SELECT * FROM metadata.coupons
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset;
    """,

    "count_all_coupons": """
        SELECT COUNT(*) FROM metadata.coupons;
    """,

    # ── Admin + User: get coupon by code ──────────────────────────────────────
    "get_coupon_by_code": """
        SELECT * FROM metadata.coupons
        WHERE coupon_code = :coupon_code;
    """,

    # ── Admin: update coupon ──────────────────────────────────────────────────
    "update_coupon_by_code": """
        UPDATE metadata.coupons
        SET
            coupon_title        = COALESCE(:coupon_title,        coupon_title),
            coupon_description  = COALESCE(:coupon_description,  coupon_description),
            discount_type       = COALESCE(:discount_type,       discount_type),
            discount_value      = COALESCE(:discount_value,      discount_value),
            min_order_amount    = COALESCE(:min_order_amount,    min_order_amount),
            max_discount_amount = COALESCE(:max_discount_amount, max_discount_amount),
            max_uses            = COALESCE(:max_uses,            max_uses),
            max_uses_per_user   = COALESCE(:max_uses_per_user,   max_uses_per_user),
            valid_from          = COALESCE(:valid_from,          valid_from),
            valid_until         = COALESCE(:valid_until,         valid_until),
            is_active           = COALESCE(:is_active,           is_active),
            applicable_to       = COALESCE(:applicable_to,       applicable_to),
            updated_by          = :updated_by,
            updated_at          = CURRENT_TIMESTAMP
        WHERE coupon_code = :coupon_code
        RETURNING *;
    """,

    # ── Admin: hard delete coupon ─────────────────────────────────────────────
    "delete_coupon_by_code": """
        DELETE FROM metadata.coupons
        WHERE coupon_code = :coupon_code
        RETURNING *;
    """,

    # ── Admin: toggle active/inactive ────────────────────────────────────────
    "toggle_coupon_status": """
        UPDATE metadata.coupons
        SET
            is_active  = NOT is_active,
            updated_by = :updated_by,
            updated_at = CURRENT_TIMESTAMP
        WHERE coupon_code = :coupon_code
        RETURNING *;
    """,

    # ── Validate: full eligibility check (called at checkout) ─────────────────
    # Returns the coupon row only if:
    #   1. coupon exists and is_active = TRUE
    #   2. CURRENT_TIMESTAMP is within valid_from..valid_until window
    #   3. global used_count < max_uses  (or max_uses IS NULL)
    "validate_coupon": """
        SELECT * FROM metadata.coupons
        WHERE coupon_code = :coupon_code
          AND is_active = TRUE
          AND valid_from <= CURRENT_TIMESTAMP
          AND (valid_until IS NULL OR valid_until >= CURRENT_TIMESTAMP)
          AND (max_uses IS NULL OR used_count < max_uses);
    """,

    # ── Validate: check per-user usage count ─────────────────────────────────
    "get_user_usage_count": """
        SELECT COUNT(*) AS usage_count
        FROM metadata.coupon_usages
        WHERE coupon_uid = :coupon_uid
          AND username   = :username;
    """,

    # ── Apply: record usage after successful order ────────────────────────────
    "record_coupon_usage": """
        INSERT INTO metadata.coupon_usages (
            coupon_uid,
            username,
            order_number,
            discount_given
        ) VALUES (
            :coupon_uid,
            :username,
            :order_number,
            :discount_given
        )
        RETURNING *;
    """,

    # ── Apply: increment global used_count ───────────────────────────────────
    "increment_used_count": """
        UPDATE metadata.coupons
        SET
            used_count = used_count + 1,
            updated_at = CURRENT_TIMESTAMP
        WHERE coupon_uid = :coupon_uid
        RETURNING used_count;
    """,

    # ── User: list all active public coupons (for coupon discovery page) ─────
    "get_active_coupons_for_user": """
        SELECT
            coupon_code,
            coupon_title,
            coupon_description,
            discount_type,
            discount_value,
            min_order_amount,
            max_discount_amount,
            valid_until,
            applicable_to
        FROM metadata.coupons
        WHERE is_active = TRUE
          AND valid_from <= CURRENT_TIMESTAMP
          AND (valid_until IS NULL OR valid_until >= CURRENT_TIMESTAMP)
          AND (max_uses IS NULL OR used_count < max_uses)
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset;
    """,

    "count_active_coupons": """
        SELECT COUNT(*) FROM metadata.coupons
        WHERE is_active = TRUE
          AND valid_from <= CURRENT_TIMESTAMP
          AND (valid_until IS NULL OR valid_until >= CURRENT_TIMESTAMP)
          AND (max_uses IS NULL OR used_count < max_uses);
    """,

    # ── User: my coupon usage history ─────────────────────────────────────────
    "get_my_coupon_history": """
            SELECT
        cu.usage_uid,
        cu.order_number,
        cu.discount_given,
        cu.used_at,
        c.coupon_code,
        c.coupon_title,
        c.discount_type,
        c.discount_value
    FROM metadata.coupon_usages AS cu
    JOIN metadata.coupons AS c ON cu.coupon_uid = c.coupon_uid
    WHERE cu.username = :username
    ORDER BY cu.used_at DESC;
    """,
}


USER_QUERIES = {

    "get_my_profile": """
        SELECT
            uid,
            username,
            first_name,
            last_name,
            email,
            phone_number,
            role,
            is_disabled,
            created_at,
            updated_at
        FROM metadata.users
        WHERE username = :username;
    """,

    "update_my_profile": """
        UPDATE metadata.users
        SET
            first_name = COALESCE(:first_name, first_name),
            last_name = COALESCE(:last_name, last_name),
            phone_number = COALESCE(:phone_number, phone_number),
            updated_at = CURRENT_TIMESTAMP
        WHERE username = :username
        RETURNING
            uid,
            username,
            first_name,
            last_name,
            email,
            phone_number,
            role,
            is_disabled
    """,

    "delete_my_profile": """
        UPDATE metadata.users
        SET
            is_disabled = TRUE,
            updated_at = CURRENT_TIMESTAMP
        WHERE username = :username
        RETURNING
            uid,
            username,
            email,
            is_disabled;
    """,

    "get_all_users": """
            SELECT
                uid,
                username,
                first_name,
                last_name,
                email,
                phone_number,
                role,
                is_disabled
            FROM metadata.users
            WHERE
            (
                :search IS NULL
                OR username ILIKE :search
                OR first_name ILIKE :search
                OR last_name ILIKE :search
                OR email ILIKE :search
            )
            ORDER BY created_at DESC
            LIMIT :limit
            OFFSET :offset;
        """,

    "count_users": """
    SELECT COUNT(*)
    FROM metadata.users
    WHERE
    (
        :search IS NULL
        OR username ILIKE :search
        OR first_name ILIKE :search
        OR last_name ILIKE :search
        OR email ILIKE :search
    );
    """,

    "get_user_by_username": """
        SELECT
            uid,
            username,
            first_name,
            last_name,
            email,
            phone_number,
            role,
            is_disabled
        FROM metadata.users
        WHERE username = :username;
    """,

    "disable_user": """
        UPDATE metadata.users
        SET
            is_disabled = TRUE,
            updated_at = CURRENT_TIMESTAMP
        WHERE username = :username
        RETURNING
            uid,
            username,
            first_name,
            last_name,
            email,
            phone_number,
            role,
            is_disabled;
        """,

    "enable_user": """
            UPDATE metadata.users
            SET
                is_disabled = FALSE,
                updated_at = CURRENT_TIMESTAMP
            WHERE username = :username
            RETURNING
                uid,
                username,
                first_name,
                last_name,
                email,
                phone_number,
                role,
                is_disabled;
            """,

    "delete_user": """
        DELETE FROM metadata.users
        WHERE username = :username
        RETURNING
            uid,
            username
        """,

    "get_users_by_role": """
        SELECT
            role,
            COUNT(*) AS total_users,
            COUNT(*) FILTER (WHERE is_disabled = FALSE) AS active_users,
            COUNT(*) FILTER (WHERE is_disabled = TRUE) AS disabled_users,
            ARRAY_AGG(username ORDER BY username) AS members
        FROM metadata.users
        GROUP BY role
        ORDER BY role;
        """,

    "check_existing_user": """
        SELECT
            username,
            email,
            phone_number
        FROM metadata.users
        WHERE username = :username
        OR email = :email
        OR phone_number = :phone_number;
    """,

    "create_user": """
        INSERT INTO metadata.users (
            username,
            first_name,
            last_name,
            email,
            phone_number,
            hashed_password,
            role,
            is_disabled,
            created_at,
            updated_at
        )
        VALUES (
            :username,
            :first_name,
            :last_name,
            :email,
            :phone_number,
            :hashed_password,
            :role,
            FALSE,
            CURRENT_TIMESTAMP,
            CURRENT_TIMESTAMP
        )
        RETURNING
            uid,
            username,
            first_name,
            last_name,
            email,
            phone_number,
            role,
            is_disabled;
        """,

}