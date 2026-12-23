from requests import PreparedRequest
from requests.auth import AuthBase


class BearerTokenAuth(AuthBase):
    """Apply FortiManager API-key bearer authentication."""

    def __init__(self, token: str) -> None:
        if not isinstance(token, str) or not token.strip():
            raise ValueError("token must be a non-empty string")
        self._token = token

    def __call__(self, request: PreparedRequest) -> PreparedRequest:
        request.headers["Authorization"] = f"Bearer {self._token}"
        return request
