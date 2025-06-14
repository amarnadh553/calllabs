"""Importing required libraries"""

from fastapi import status
from fastapi.security import SecurityScopes
from fastapi import Request,HTTPException,status
from starlette.datastructures import MutableHeaders

class APIBaseException(Exception):
    """
    A base exception class for the MDR API.

    Attributes:
        status_code (int, optional): The HTTP status code for the exception. Defaults to None.
    """

    status_code: int or None  = None # type: ignore

    def __init__(self, msg):
        self.msg = msg
        self.headers = MutableHeaders()

class NotAuthenticatedException(APIBaseException):
    """
    An exception raised when the client must authenticate itself or get a fresh token.

    Attributes:
        status_code (int): The HTTP status code for the exception (401).
    """

    status_code = status.HTTP_401_UNAUTHORIZED

class ForbiddenException(APIBaseException):
    """
    An exception raised when a client is identified, but does not have the right to perform the requested action on the resource.

    Attributes:
        status_code (int): The HTTP status code for the exception (403).
    """

    status_code = status.HTTP_403_FORBIDDEN

wrong_credentials_exception = HTTPException(
                                status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Incorrect username or password",
                                headers={"WWW-Authenticate": "Bearer"},
                               )
credentials_exception = HTTPException(
                                status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Could not validate credentials",
                                headers={"WWW-Authenticate": "Bearer"},
                            )
wrong_otp_exception = HTTPException(
                                status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="OTP incorrect",
                                headers={"WWW-Authenticate": "Bearer"},
                            )

email_already_registered_exception = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Email already registered",
)

phone_already_registered_exception = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Phone number already registered",
)
failed_to_send_otp_exception = HTTPException(
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    detail="Failed to send OTP email"
    )

otp_expired_exception = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="OTP expired"
)

invalid_otp_exception = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Invalid OTP"
)

user_not_found_exception = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="User not found"
)

otp_not_found_exception = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="OTP not found"
)

email_not_registered_exception = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Email not registered"
)

otp_verification_failed_exception = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="OTP verification failed"
)