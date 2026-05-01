from calllabs.utils.sql_runner import execute_sql_tables
from calllabs.config.constants import (SCHEMA, USERS_TABLE, USER_OTP_TABLE, TESTS_TABLE,
                                        CATEGORIES_TABLE, PACKAGES_TABLE,CART_TABLE, ORDERS_TABLE,
                                        ORDER_ITEMS_TABLE, DAILY_SUMMARY_TABLE, COUPONS_TABLE, COUPON_USAGES_TABLE)
import os

sql_params = [
    {
        "file_name": "create_user_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": USERS_TABLE
    },
    {
        "file_name": "create_user_otp_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": USER_OTP_TABLE,
        "FOREIGN_KEY_TABLE": USERS_TABLE
    },
    {
        "file_name": "create_tests_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": TESTS_TABLE
    },
    {
        "file_name": "create_categories_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": CATEGORIES_TABLE
    },
    {
        "file_name": "create_packages_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": PACKAGES_TABLE
    },
    {
        "file_name": "create_cart_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": CART_TABLE,
        "FOREIGN_KEY_TABLE": USERS_TABLE
    },
    {
        "file_name": "create_orders_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": ORDERS_TABLE,
        "FOREIGN_KEY_TABLE": USERS_TABLE
    },
    {
        "file_name": "create_order_items_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": ORDER_ITEMS_TABLE,
        "FOREIGN_KEY_TABLE": ORDERS_TABLE
    },
    {
        "file_name": "create_daily_summary_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": DAILY_SUMMARY_TABLE
    },
    {
        "file_name": "create_coupons_table.sql",
        "SCHEMA": SCHEMA,
        "TABLE_NAME": COUPONS_TABLE,
    },
    # {
    #     "file_name": "create_coupon_usages_table.sql",
    #     "SCHEMA": SCHEMA,
    #     "TABLE_NAME": COUPON_USAGES_TABLE,
    #     "FOREIGN_KEY_TABLE": USERS_TABLE,
    # },
    {
    "file_name": "create_coupon_usages_table.sql",
    "SCHEMA": SCHEMA,
    "TABLE_NAME": COUPONS_TABLE,          # ✅ parent table
    "USAGE_TABLE": COUPON_USAGES_TABLE,   # ✅ actual table to create
    "FOREIGN_KEY_TABLE": USERS_TABLE,
},
 

]

if __name__ == "__main__":
    sql_folder_path = os.path.join(os.getcwd(), "calllabs", "sql", "tables")
    execute_sql_tables(sql_params, sql_folder_path)
