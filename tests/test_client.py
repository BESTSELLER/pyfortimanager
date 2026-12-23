import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from pyfortimanager.core.fortimanager import FortiManager
from pyfortimanager.core.responses import FortiManagerError
from pyfortimanager.models.fortigates import FortiGates


class TestFortiManager(unittest.TestCase):
    def setUp(self):
        self.api = SimpleNamespace(
            host="https://fortimanager.example.com",
            token="token",
            verify=False,
            proxy_timeout=30,
            adom="root",
        )
        self.client = FortiManager(api=self.api)

    @patch("pyfortimanager.core.fortimanager.requests.post")
    def test_post_uses_configured_timeout_and_returns_first_result(self, mock_post):
        response = Mock()
        response.status_code = 200
        result = {"status": {"code": 0}, "data": {"id": 42}}
        response.json.return_value = {"result": [result]}
        mock_post.return_value = response

        actual = self.client.post("get", {"url": "/sys/status"})

        self.assertEqual(actual, result)
        self.assertEqual(mock_post.call_args.kwargs["timeout"], 30)

    @patch("pyfortimanager.core.fortimanager.requests.post")
    def test_post_rejects_http_and_malformed_json_responses(self, mock_post):
        response = Mock()
        response.status_code = 502
        mock_post.return_value = response

        with self.assertRaisesRegex(FortiManagerError, "HTTP 502"):
            self.client.post("get", {"url": "/sys/status"})

        response.status_code = 200
        response.json.side_effect = ValueError
        with self.assertRaisesRegex(FortiManagerError, "Invalid JSON"):
            self.client.post("get", {"url": "/sys/status"})

    def test_fortigate_ipsec_methods_use_vdom_paths(self):
        fortigates = FortiGates(api=self.api)
        fortigates.post = Mock()

        fortigates.ipsec_phase1_interfaces("FGT1", vdom="corp")
        fortigates.post.assert_called_once_with(
            method="get",
            params={"url": "/pm/config/device/FGT1/vdom/corp/vpn/ipsec/phase1-interface"},
        )

        fortigates.post.reset_mock()
        fortigates.ipsec_phase2_interfaces("FGT1", vdom="corp")
        fortigates.post.assert_called_once_with(
            method="get",
            params={"url": "/pm/config/device/FGT1/vdom/corp/vpn/ipsec/phase2-interface"},
        )

    def test_fortigate_update_keeps_zero_coordinates_and_firmware_version(self):
        fortigates = FortiGates(api=self.api)
        fortigates.post = Mock()

        fortigates.update(
            "FGT1",
            latitude=0,
            longitude=0,
            prefer_img_ver="7.2.8",
        )

        fortigates.post.assert_called_once_with(
            method="update",
            params={
                "url": "/dvmdb/adom/root/device/FGT1",
                "data": {
                    "latitude": 0,
                    "longitude": 0,
                    "prefer_img_ver": "7.2.8",
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
