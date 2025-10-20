
class TestMessages:
    TEST_NOT_FOUND = "Test not found in the system."
    TEST_CREATED = "Test has been successfully created."
    TEST_UPDATED = "Test details have been successfully updated."
    TEST_DELETED = "Test has been successfully deleted."
    TEST_FETCHED = "Test details retrieved successfully."
    FAILED_GET_TESTS = "Unable to retrieve tests at the moment. Please try again later."

    FAILED_CREATE_TEST = "Failed to create test"
    FAILED_UPDATE_TEST = "Failed to update test"
    FAILED_DELETE_TEST = "Failed to delete test"

    # Success messages
    SUCCESS_CREATE_TEST = "Test created successfully."
    SUCCESS_UPDATE_TEST = "Test updated successfully."
    SUCCESS_DELETE_TEST = "Test deleted successfully."

    # Login messages
    LOGIN_SUCCESS = "Login successful."
    LOGIN_FAILED = "Login failed. Please check your OTP and try again."

    # Signup messages
    VERIFY_USER = "User signed up successfully."
    VERIFY_USER_FAILED = "Signup failed. User may already exist or input is invalid."

    # OTP messages    
    OTP_VERIFIED = "OTP verified successfully."
    OTP_VERIFICATION_FAILED= "OTP verification failed"
    UNABLE_SEND_OTP = "Unable to Send OTP"
    SEND_OTP = "OTP sent successfully"

class PackageMessages:
    PACKAGE_CREATED = "Package created successfully"
    FAILED_CREATE_PACKAGE = "Failed to create package"
    PACKAGE_FETCHED = "Package fetched successfully"
    PACKAGE_UPDATED = "Package updated successfully"
    PACKAGE_DELETED = "Package deleted successfully"
    PACKAGE_NOT_FOUND = "Package not found"
