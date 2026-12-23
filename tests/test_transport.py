import unittest
from unittest.mock import Mock, patch

import requests

from pyfortimanager.core.errors import (
    FortiManagerAPIError,
    FortiManagerConnectionError,
    FortiManagerHTTPError,
    FortiManagerProtocolError,
)
from pyfortimanager.core.transport import FortiManagerTransport


class FortiManagerTransportTests(unittest.TestCase):
    def setUp(self):
        self.success_result = {"status": {"code": 0}, "data": []}

    def make_response(self, status_code=200, payload=None):
        response = Mock(spec=["status_code", "json"])
        response.status_code = status_code
        response.json.return_value = (
            {"result": [self.success_result]} if payload is None else payload
        )
        return response

    def make_session(self):
        return Mock(spec=requests.Session)

    def make_transport(self, session, retries=0, **kwargs):
        transport = FortiManagerTransport(
            host="https://fmg.example/",
            token="token",
            session=session,
            retries=retries,
            **kwargs,
        )
        self.addCleanup(transport.close)
        return transport

    def test_posts_json_rpc_envelope_with_configured_connection_options(self):
        session = self.make_session()
        session.post.return_value = self.make_response()
        transport = self.make_transport(
            session,
            timeout=(2, 8),
            verify="/etc/ssl/certs/fortimanager.pem",
            proxies={"https": "http://proxy.example:8080"},
            headers={"X-Request-Source": "test"},
        )
        params = {"url": "/sys/status"}

        result = transport.post("get", params)
        transport.post("get", params)

        self.assertEqual(result, self.success_result)
        self.assertEqual(session.post.call_count, 2)
        first_call, second_call = session.post.call_args_list
        self.assertEqual(first_call.args[0], "https://fmg.example/jsonrpc")
        self.assertEqual(
            first_call.kwargs["json"],
            {"method": "get", "params": [params], "id": 1},
        )
        self.assertEqual(second_call.kwargs["json"]["id"], 2)
        self.assertEqual(first_call.kwargs["timeout"], (2, 8))
        self.assertEqual(first_call.kwargs["verify"], "/etc/ssl/certs/fortimanager.pem")
        self.assertEqual(first_call.kwargs["proxies"], {"https": "http://proxy.example:8080"})
        self.assertEqual(first_call.kwargs["headers"], {"X-Request-Source": "test"})

    def test_json_rpc_error_preserves_code_message_and_response(self):
        envelope = {"error": {"code": -32600, "message": "Invalid request"}}
        session = self.make_session()
        session.post.return_value = self.make_response(payload=envelope)
        transport = self.make_transport(session)

        with self.assertRaises(FortiManagerAPIError) as raised:
            transport.post("get", {})

        self.assertEqual(raised.exception.code, -32600)
        self.assertEqual(raised.exception.message, "Invalid request")
        self.assertEqual(raised.exception.response, envelope)

    def test_http_and_json_errors_have_sdk_specific_exceptions(self):
        session = self.make_session()
        session.post.return_value = self.make_response(status_code=401)
        transport = self.make_transport(session, retries=2)

        with self.assertRaises(FortiManagerHTTPError) as http_error:
            transport.post("get", {})

        self.assertEqual(http_error.exception.status_code, 401)
        session.post.assert_called_once()

        response = self.make_response()
        response.json.side_effect = ValueError("invalid json")
        json_session = self.make_session()
        json_session.post.return_value = response
        transport = self.make_transport(json_session)

        with self.assertRaises(FortiManagerProtocolError):
            transport.post("get", {})

    def test_malformed_json_rpc_envelopes_raise_protocol_errors(self):
        malformed_envelopes = ([], {}, {"result": []}, {"result": [{"status": {"code": True}}]})
        for envelope in malformed_envelopes:
            with self.subTest(envelope=envelope):
                session = self.make_session()
                session.post.return_value = self.make_response(payload=envelope)
                transport = self.make_transport(session)

                with self.assertRaises(FortiManagerProtocolError):
                    transport.post("get", {})

    def test_get_retries_connection_errors_and_returns_success(self):
        session = self.make_session()
        session.post.side_effect = [
            requests.Timeout("temporary timeout"),
            self.make_response(),
        ]
        transport = self.make_transport(session, retries=1)

        with patch("pyfortimanager.core.transport.time.sleep") as sleep:
            result = transport.post("get", {})

        self.assertEqual(result, self.success_result)
        self.assertEqual(session.post.call_count, 2)
        sleep.assert_called_once()

    def test_write_requests_are_not_retried_and_connection_error_is_chained(self):
        connection_error = requests.ConnectionError("connection refused")
        session = self.make_session()
        session.post.side_effect = connection_error
        transport = self.make_transport(session, retries=3)

        with patch("pyfortimanager.core.transport.time.sleep") as sleep:
            with self.assertRaises(FortiManagerConnectionError) as raised:
                transport.post("update", {"url": "/sys/status"})

        session.post.assert_called_once()
        sleep.assert_not_called()
        self.assertIs(raised.exception.__cause__, connection_error)

    def test_get_stops_after_retry_limit_and_chains_connection_error(self):
        connection_error = requests.Timeout("unavailable")
        session = self.make_session()
        session.post.side_effect = connection_error
        transport = self.make_transport(session, retries=2)

        with patch("pyfortimanager.core.transport.time.sleep") as sleep:
            with self.assertRaises(FortiManagerConnectionError) as raised:
                transport.post("get", {})

        self.assertEqual(session.post.call_count, 3)
        self.assertEqual(sleep.call_count, 2)
        self.assertIs(raised.exception.__cause__, connection_error)

    def test_transient_http_errors_are_retried(self):
        session = self.make_session()
        session.post.side_effect = [
            self.make_response(status_code=503),
            self.make_response(),
        ]
        transport = self.make_transport(session, retries=1)

        with patch("pyfortimanager.core.transport.time.sleep") as sleep:
            result = transport.post("get", {})

        self.assertEqual(result, self.success_result)
        self.assertEqual(session.post.call_count, 2)
        sleep.assert_called_once()

    def test_closes_owned_session_but_not_caller_owned_session(self):
        owned_session = self.make_session()
        with patch(
            "pyfortimanager.core.transport.requests.Session",
            return_value=owned_session,
        ):
            owned_transport = FortiManagerTransport("https://fmg.example", "token")

        owned_transport.close()
        owned_transport.close()
        owned_session.close.assert_called_once_with()
        with self.assertRaises(FortiManagerConnectionError):
            owned_transport.post("get", {})

        caller_session = self.make_session()
        caller_transport = self.make_transport(caller_session)
        caller_transport.close()
        caller_session.close.assert_not_called()


if __name__ == "__main__":
    unittest.main()
