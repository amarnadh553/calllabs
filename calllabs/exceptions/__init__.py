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

class NotFoundException(APIBaseException):
    """
    Raised when a requested resource is not found.
    """
    status_code = status.HTTP_404_NOT_FOUND

class ConflictException(APIBaseException):
    """
    Raised when a resource conflict occurs (e.g., duplicate entry).
    """
    status_code = status.HTTP_409_CONFLICT