"""Importing required libraries"""

from fastapi import status
from fastapi import HTTPException,status


class AuthExceptionFactory:
    """
    Factory for generating authentication-related HTTP exceptions with shared properties.
    """
    @staticmethod
    def create(detail: str, status_code: int = status.HTTP_401_UNAUTHORIZED) -> HTTPException:
        return HTTPException(
            status_code=status_code,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"} if status_code == status.HTTP_401_UNAUTHORIZED else None,
        )


class AuthExceptions:
    """
    Predefined authentication-related exceptions, all using the factory for consistency.
    """

    # 401 Unauthorized
    wrong_credentials_exception = AuthExceptionFactory.create("Incorrect username or password")
    credentials_exception = AuthExceptionFactory.create("Could not validate credentials")
    wrong_otp_exception = AuthExceptionFactory.create("OTP incorrect")
    email_already_registered_exception = AuthExceptionFactory.create("Email already registered")

    # 400 Bad Request
    phone_already_registered_exception = AuthExceptionFactory.create("Phone number already registered", status.HTTP_400_BAD_REQUEST)
    otp_expired_exception = AuthExceptionFactory.create("OTP expired", status.HTTP_400_BAD_REQUEST)
    invalid_otp_exception = AuthExceptionFactory.create("Invalid OTP", status.HTTP_400_BAD_REQUEST)
    otp_verification_failed_exception = AuthExceptionFactory.create("OTP verification failed", status.HTTP_400_BAD_REQUEST)

    # 404 Not Found
    user_not_found_exception = AuthExceptionFactory.create("User not found", status.HTTP_404_NOT_FOUND)
    otp_not_found_exception = AuthExceptionFactory.create("OTP not found", status.HTTP_404_NOT_FOUND)
    email_not_registered_exception = AuthExceptionFactory.create("Email not registered", status.HTTP_404_NOT_FOUND)

    # 500 Internal Server Error
    failed_to_send_otp_exception = AuthExceptionFactory.create("Failed to send OTP email", status.HTTP_500_INTERNAL_SERVER_ERROR)