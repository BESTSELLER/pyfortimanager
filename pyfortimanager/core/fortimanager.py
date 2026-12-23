from typing import TYPE_CHECKING, Any, Mapping

if TYPE_CHECKING:
    from pyfortimanager.core.api import Api


class FortiManager:
    """Base class for FortiManager API resources."""

    def __init__(self, api: "Api") -> None:
        self.api = api
        self.base_url = self.api._transport.base_url

    def post(self, method: str, params: Mapping[str, Any]) -> Any:
        """Send a JSON-RPC request to FortiManager.

        Args:
            method: JSON-RPC operation such as get, exec, add, set, update, or delete.
            params: Request parameters containing the endpoint URL and its data.

        Returns:
            The first result object, preserving FortiManager's response structure.
        """
        return self.api._transport.post(method=method, params=params)
