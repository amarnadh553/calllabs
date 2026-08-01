"""Required Constants"""

from dotenv import load_dotenv
from datetime import timedelta
import os

# load_dotenv(os.getcwd()+os.sep+"calllabs"+os.sep+".env",override=False)
load_dotenv()

# Strings that evaluate to False when converted to uppercase
UPPERCASE_FALSE_STRINGS = ("", "FALSE", "0", "OFF", "NO")

#schema
SCHEMA = os.getenv("SCHEMA")
API_HOST = os.getenv("API_HOST")
API_PORT = os.getenv("API_PORT")


# ------------------------------------------------------------------------------------
# Table Names

USERS_TABLE = os.getenv("USERS_TABLE")
USER_OTP_TABLE = os.getenv("USER_OTP_TABLE")
TESTS_TABLE = os.getenv("TESTS_TABLE")
CATEGORIES_TABLE = os.getenv("CATEGORIES_TABLE")
PACKAGES_TABLE = os.getenv("PACKAGES_TABLE")
CART_TABLE = os.getenv("CART_TABLE")
ORDERS_TABLE = os.getenv("ORDERS_TABLE")
ORDER_ITEMS_TABLE = os.getenv("ORDER_ITEMS_TABLE")
DAILY_SUMMARY_TABLE = os.getenv("DAILY_SUMMARY_TABLE")
COUPONS_TABLE = os.getenv("COUPONS_TABLE")
COUPON_USAGES_TABLE = os.getenv("COUPON_USAGES_TABLE")





DEPLOY = os.environ.get("DEPLOY", "false").upper().strip() not in (UPPERCASE_FALSE_STRINGS)  # dev
DEV = os.environ.get("DEV", "false").upper().strip() not in (UPPERCASE_FALSE_STRINGS)  # dev
RELOAD = True if DEV else False

# Using in Error Response
DATE_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S.%f%z"

## Database Credentials
DB_SETTINGS = {
                "database":os.getenv("DATABASE"," "),
                "host": os.getenv("HOST"," "),
                "port" :  os.getenv("PORT"," "),
                "user": os.getenv("USER"," "),
                "password" : os.getenv("PASSWORD"," ") ,
                "driver":  os.getenv("DRIVER"," ")
            }

MAIL_SETTINGS = {"from":os.getenv('FROM_EMAIL'),
                 "password":os.getenv('EMAIL_PASSWORD'),
                 "server":os.getenv('SMTP_SERVER'),
                 "port":os.getenv('SMTP_PORT')}

# ------------------------------------------------------------------------------------

SUCCESS = "Success"
FAILED = "Failed"


# --------------------------- Messages------------------------------------------------


# VERIFY_USER = "User signed up successfully."
# VERIFY_USER_FAILED = "Signup failed. User may already exist or input is invalid."

# UNABLE_SEND_OTP = "Unable to Send OTP"
# SEND_OTP = "OTP sent successfully"

# OTP_VERIFIED = "OTP verified successfully."
# OTP_VERIFICATION_FAILED= "OTP verification failed"

# RESEND_OTP_FAILED = "Resend OTP failed. User may not exist or input is invalid."
# RESEND_OTP = "Resend OTP successfully."


# TEST_NOT_FOUND = "Test not found in the system."
# TEST_CREATED = "Test has been successfully created."
# TEST_UPDATED = "Test details have been successfully updated."
# TEST_DELETED = "Test has been successfully deleted."
# TEST_FETCHED = "Test details retrieved successfully."
# FAILED_GET_TESTS = "Unable to retrieve tests at the moment. Please try again later."