"""Custom exceptions for the sprite API."""


class SpriteAPIException(Exception):
    """Base exception for sprite API errors."""

    def __init__(
        self, code: str, message: str, details: dict[str, object] | None = None
    ) -> None:
        """Initialize the exception.

        Args:
            code: Error code for client reference
            message: Human-readable error message
            details: Additional error details
        """
        self.code = code
        self.message = message
        self.details = details
        super().__init__(message)


class QianwenAPIException(SpriteAPIException):
    """Exception raised when Qianwen API calls fail."""

    def __init__(
        self,
        message: str,
        details: dict[str, object] | None = None,
        status_code: int | None = None,
    ) -> None:
        """Initialize the exception.

        Args:
            message: Error message from Qianwen API
            details: Additional error details
            status_code: HTTP status code from API response
        """
        error_details: dict[str, object] = details or {}
        if status_code is not None:
            error_details["status_code"] = status_code
        super().__init__("QIANWEN_API_ERROR", message, error_details)


class ImageProcessingException(SpriteAPIException):
    """Exception raised when image processing fails."""

    def __init__(self, message: str, details: dict[str, object] | None = None) -> None:
        """Initialize the exception.

        Args:
            message: Error message describing the processing failure
            details: Additional error details
        """
        super().__init__("IMAGE_PROCESSING_ERROR", message, details)


class RequestNotFoundException(SpriteAPIException):
    """Exception raised when a request ID is not found."""

    def __init__(self, request_id: str) -> None:
        """Initialize the exception.

        Args:
            request_id: The request ID that was not found
        """
        super().__init__(
            "REQUEST_NOT_FOUND",
            f"Request {request_id} not found",
            {"request_id": request_id},
        )
