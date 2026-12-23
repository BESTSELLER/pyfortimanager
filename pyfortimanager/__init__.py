"""Python client library for FortiManager."""

from pyfortimanager.core.api import (
    Api,
    FortiManagerAPIError,
    FortiManagerConnectionError,
    FortiManagerError,
    FortiManagerHTTPError,
    FortiManagerProtocolError,
)

api = Api
__version__ = "2.4.0"

__all__ = [
    "Api",
    "api",
    "FortiManagerAPIError",
    "FortiManagerConnectionError",
    "FortiManagerError",
    "FortiManagerHTTPError",
    "FortiManagerProtocolError",
    "__version__",
]
