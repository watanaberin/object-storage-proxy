"""Custom exceptions and error handling."""

from enum import IntEnum
from typing import Optional, Dict
from fastapi import Request, status
from fastapi.responses import JSONResponse


class CommonCode(IntEnum):
    """Common error codes."""
    
    OK = 0
    CLASS_VALIDATION_FAILED = 1
    NO_THIS_ACCOUNT = 2
    DUPLICATED = 3
    MIN_LEN_LIMIT = 4
    MAX_LEN_LIMIT = 5
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    BAD_GATEWAY = 502
    PENDING = 600
    UNKNOWN = 666


COMMON_MESSAGES: Dict[CommonCode, str] = {
    CommonCode.OK: "Success.",
    CommonCode.CLASS_VALIDATION_FAILED: "The DTO conversion process did not pass.",
    CommonCode.NO_THIS_ACCOUNT: "The account does not exist.",
    CommonCode.DUPLICATED: "Duplicated records.",
    CommonCode.UNAUTHORIZED: "Unauthorized.",
    CommonCode.FORBIDDEN: "No right to visit the resource.",
    CommonCode.NOT_FOUND: "The interface address or resource does not exist.",
    CommonCode.BAD_GATEWAY: "Upstream server return abnormal errors.",
    CommonCode.PENDING: "Mission is in progress, Please check again later.",
    CommonCode.UNKNOWN: "Unknown error inside.",
    CommonCode.MIN_LEN_LIMIT: "Less than minimum length.",
    CommonCode.MAX_LEN_LIMIT: "Greater than the maximum length.",
}


class CommonException(Exception):
    """Custom exception with error code and HTTP status."""
    
    def __init__(
        self,
        code: CommonCode,
        message: Optional[str] = None,
        http_status: int = status.HTTP_400_BAD_REQUEST
    ):
        """
        Initialize common exception.
        
        Args:
            code: Error code from CommonCode enum
            message: Custom error message (uses default if not provided)
            http_status: HTTP status code to return
        """
        self.code = code
        self.message = message or COMMON_MESSAGES.get(code, "Unknown error")
        self.http_status = http_status
        self.error_type = COMMON_MESSAGES.get(code)
        super().__init__(self.message)
    
    def to_dict(self) -> dict:
        """Convert exception to dictionary for JSON response."""
        return {
            "code": self.code,
            "message": self.message,
            "errorType": self.error_type,
        }


async def common_exception_handler(
    request: Request,
    exc: CommonException
) -> JSONResponse:
    """
    FastAPI exception handler for CommonException.
    
    Args:
        request: The incoming request
        exc: The raised CommonException
        
    Returns:
        JSON response with error details
    """
    return JSONResponse(
        status_code=exc.http_status,
        content=exc.to_dict()
    )
