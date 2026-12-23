import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from pyfortimanager.models.fortiaps import FortiAPs


class TestFortiAPFirmwareUpgrade(unittest.TestCase):
    def setUp(self):
        self.client = FortiAPs(
            api=SimpleNamespace(host="https://fmg.test", adom="Unicorn-Offices")
        )
        self.client.post = Mock()

    def test_firmware_upgrade_uses_requested_adom(self):
        self.client.upgrade(
            fortigate="DK-T10-FG1",
            wtp_id="FP441KTF25030489",
            image="7.6.5-b1105",
            adom="Unicorn-Offices",
        )

        self.client.post.assert_called_once_with(
            method="exec",
            params={
                "url": "/um/image/upgrade/ext",
                "data": {
                    "adom": "Unicorn-Offices",
                    "create_task": "enable",
                    "devices": [
                        {
                            "controllers": [
                                {"id": "FP441KTF25030489", "image": "7.6.5-b1105"}
                            ],
                            "name": "DK-T10-FG1",
                        }
                    ],
                    "flags": 0,
                },
            },
        )

    def test_firmware_upgrade_defaults_to_client_adom(self):
        self.client.upgrade(
            fortigate="DK-T10-FG1",
            wtp_id="FP441KTF25030489",
            image="7.6.5-b1105",
        )

        self.assertEqual(
            self.client.post.call_args.kwargs["params"]["data"]["adom"],
            "Unicorn-Offices",
        )
