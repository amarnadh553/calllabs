from calllabs.config.constants import SCHEMA, USERS_TABLE, USER_OTP_TABLE

sql_params = {
    {"file_name":"create_user_otp_table.sql", "SCHEMA": SCHEMA,"TABLE_NAME": USER_OTP_TABLE,"FOREIGN_KEY_TABLE": USERS_TABLE},
    {"file_name":"create_user_table.sql", "SCHEMA": SCHEMA,"TABLE_NAME": USERS_TABLE}
}