import requests

from .responses import FortiManagerError, first_result


class FortiManager:
    """API class for FortiManager login management and post requests."""

    def __init__(self, api, **kwargs):
        self.api = api
        self.base_url = f"{self.api.host}/jsonrpc"

    def post(self, method: str, params: dict):
        """Sends a POST request to the FortiManager API.

        Args:
            method (str): get, exec, add, set, update, delete.
            params (dict): Payload data to send with the request.

        Returns:
            dict: JSON data.
        """

        headers = {"Authorization": f"Bearer {self.api.token}"}

        data = {"method": method, "params": [params]}

        response = requests.post(
            url=self.base_url,
            json=data,
            verify=self.api.verify,
            headers=headers,
            timeout=getattr(self.api, "proxy_timeout", 60),
        )

        if response.status_code != 200:
            raise FortiManagerError(
                f"FortiManager returned HTTP {response.status_code}."
            )
        try:
            payload = response.json()
        except ValueError as exc:
            raise FortiManagerError("Invalid JSON from FortiManager.") from exc
        return first_result(payload)
