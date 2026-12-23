import time
from threading import Lock
from typing import Any, Mapping, Optional, Tuple, Union
from urllib.parse import urlsplit

import requests

from pyfortimanager.core.auth import BearerTokenAuth
from pyfortimanager.core.errors import (
    FortiManagerAPIError,
    FortiManagerConnectionError,
    FortiManagerHTTPError,
    FortiManagerProtocolError,
)
from pyfortimanager.core.responses import read_status

Timeout = Union[float, Tuple[float, float]]


class FortiManagerTransport:
    """Send and validate FortiManager JSON-RPC requests over HTTP."""

    def __init__(
        self,
        host: str,
        token: str,
        verify: Union[bool, str] = True,
        timeout: Timeout = 30.0,
        retries: int = 2,
        proxies: Optional[Mapping[str, str]] = None,
        headers: Optional[Mapping[str, str]] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        parsed_host = urlsplit(host) if isinstance(host, str) else None
        if (
            parsed_host is None
            or parsed_host.scheme not in ("http", "https")
            or not parsed_host.netloc
            or parsed_host.query
            or parsed_host.fragment
        ):
            raise ValueError("host must be an HTTP or HTTPS base URL")
        if isinstance(timeout, tuple):
            valid_timeout = len(timeout) == 2 and all(
                isinstance(value, (int, float)) and value > 0 for value in timeout
            )
        else:
            valid_timeout = isinstance(timeout, (int, float)) and timeout > 0
        if not valid_timeout:
            raise ValueError("timeout values must be greater than zero")
        if retries < 0:
            raise ValueError("retries must be zero or greater")

        self.base_url = f"{host.rstrip('/')}/jsonrpc"
        self.verify = verify
        self.timeout = timeout
        self.retries = retries
        self.proxies = dict(proxies) if proxies is not None else None
        self.headers = dict(headers) if headers is not None else None
        self.auth = BearerTokenAuth(token)
        self.session = session if session is not None else requests.Session()
        self._owns_session = session is None
        self._request_id = 0
        self._request_id_lock = Lock()
        self._closed = False

    def post(self, method: str, params: Mapping[str, Any]) -> Any:
        """Post one JSON-RPC request and return its first result object."""
        if self._closed:
            raise FortiManagerConnectionError("FortiManager client is closed")
        if not isinstance(method, str) or not method:
            raise ValueError("method must be a non-empty string")
        if not isinstance(params, Mapping):
            raise TypeError("params must be a mapping")

        request_id = self._next_request_id()
        payload = {"method": method, "params": [params], "id": request_id}
        attempts = self.retries if method.lower() == "get" else 0

        for attempt in range(attempts + 1):
            try:
                response = self.session.post(
                    self.base_url,
                    json=payload,
                    auth=self.auth,
                    headers=self.headers,
                    proxies=self.proxies,
                    timeout=self.timeout,
                    verify=self.verify,
                )
            except requests.RequestException as error:
                if attempt < attempts:
                    self._wait_before_retry(attempt)
                    continue
                raise FortiManagerConnectionError(
                    "FortiManager request could not be completed"
                ) from error

            if response.status_code in (429, 500, 502, 503, 504) and attempt < attempts:
                self._wait_before_retry(attempt)
                continue
            if not 200 <= response.status_code < 300:
                raise FortiManagerHTTPError(response.status_code)

            try:
                envelope = response.json()
            except ValueError as error:
                raise FortiManagerProtocolError(
                    "FortiManager response was not valid JSON"
                ) from error
            return self._extract_result(envelope)

        raise FortiManagerConnectionError("FortiManager request failed after retries")

    def close(self) -> None:
        """Close the HTTP session if this transport owns it."""
        if not self._closed:
            if self._owns_session:
                self.session.close()
            self._closed = True

    def _next_request_id(self) -> int:
        with self._request_id_lock:
            self._request_id += 1
            return self._request_id

    @staticmethod
    def _wait_before_retry(attempt: int) -> None:
        time.sleep(min(0.5 * (2**attempt), 2.0))

    @staticmethod
    def _extract_result(envelope: Any) -> Any:
        if not isinstance(envelope, dict):
            raise FortiManagerProtocolError("FortiManager response must be a JSON object")

        error = envelope.get("error")
        if error is not None:
            if isinstance(error, dict):
                code = error.get("code")
                message = str(error.get("message", "Unknown JSON-RPC error"))
            else:
                code = None
                message = str(error)
            raise FortiManagerAPIError(code, message, response=envelope)

        results = envelope.get("result")
        if not isinstance(results, list) or not results:
            raise FortiManagerProtocolError("FortiManager response did not contain a result object")
        result = results[0]
        try:
            read_status(result)
        except requests.RequestException as error:
            raise FortiManagerProtocolError(
                "FortiManager response has an invalid status"
            ) from error
        return result
