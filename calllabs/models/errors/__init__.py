"""Importing required libraries"""
from fastapi import Request
from datetime import datetime
from pydantic import BaseModel,Field
from calllabs.config.constants import DATE_TIME_FORMAT


class ErrorResponse(BaseModel):
    """
    A response model for error handling.
    
    This model is used to return error responses in a standardized format.
    """
    type: str = Field(..., description="Exception class.")
    message: str = Field(..., description="More information about the error.")
    time: datetime = Field(
        ..., description="The point in time when the error occurred."
    )
    path: str = Field(..., description="The url/path of the request.")
    method: str = Field(..., description="The HTTP method of the request.")

    def __init__(self, request: Request, exception: Exception, **data) -> None:
        """
        Initializes the ErrorResponse instance.

        :param request: The request object.
        :param exception: The exception that occurred.
        :param data: Additional data to be included in the response.
        """
        super().__init__(
            type=type(exception).__name__,
            message=str(getattr(exception, "msg", None) or exception),
            time=datetime.utcnow().strftime(DATE_TIME_FORMAT),
            path=str(request.url),
            method=request.method,
            **data,
        )
