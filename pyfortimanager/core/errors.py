from typing import Any, Optional, Union

from requests.exceptions import RequestException


class FortiManagerError(RequestException):
    """Base exception for FortiManager client errors."""


class FortiManagerConnectionError(FortiManagerError):
    """Raised when an HTTP request cannot be completed."""


class FortiManagerHTTPError(FortiManagerError):
    """Raised when FortiManager responds with a non-success HTTP status."""

    def __init__(self, status_code: int) -> None:
        self.status_code = status_code
        super().__init__(f"FortiManager returned HTTP status {status_code}")


class FortiManagerProtocolError(FortiManagerError):
    """Raised when a response is not a valid FortiManager JSON-RPC envelope."""


class FortiManagerAPIError(FortiManagerError):
    """Raised for a JSON-RPC-level error returned by FortiManager."""

    def __init__(
        self,
        code: Optional[Union[int, str]],
        message: str,
        response: Any = None,
    ) -> None:
        self.code = code
        self.message = message
        super().__init__(f"FortiManager API error {code}: {message}")
        self.response = response
