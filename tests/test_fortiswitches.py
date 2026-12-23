import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from pyfortimanager.models.fortiswitches import FortiSwitches


class TestFortiSwitchDeviceDatabase(unittest.TestCase):
    def setUp(self):
        self.client = FortiSwitches(
            api=SimpleNamespace(host="https://fmg.test", adom="Unicorn-Offices")
        )
        self.serial = "S148FFTF25050952"
        self.base_url = (
            "/pm/config/device/DK-T10-FG1/vdom/root/switch-controller/managed-switch"
        )
        self.existing = {
            "status": {"code": 0, "message": "OK"},
            "data": [{"switch-id": "DK-T10-SW3", "sn": self.serial, "ports": []}],
        }
        self.success = {"status": {"code": 0, "message": "OK"}}
        self.client.post = Mock(side_effect=[self.existing, self.success])

    def test_create_separates_hostname_from_hardware_serial(self):
        self.client.add_to_fortigate(
            name="DK-T10-SW3", switch_id=self.serial, fortigate="DK-T10-FG1"
        )

        self.client.post.assert_called_once_with(
            method="add",
            params={
                "url": self.base_url,
                "data": {"switch-id": "DK-T10-SW3", "sn": self.serial},
            },
        )

    def test_firmware_upgrade_uses_the_requested_adom(self):
        self.client.api.adom = "root"
        self.client.upgrade(
            fortigate="DK-T10-FG1",
            switch_id=self.serial,
            image="7.6.8-b1164",
            adom="Unicorn-Offices",
        )

        self.assertEqual(self.client.post.call_args.kwargs["method"], "exec")
        params = self.client.post.call_args.kwargs["params"]
        self.assertEqual(params["url"], "/um/image/upgrade/ext")
        self.assertEqual(params["data"]["adom"], "Unicorn-Offices")
        self.assertEqual(
            params["data"]["devices"][0]["controllers"],
            [{"id": self.serial, "image": "7.6.8-b1164"}],
        )

    def test_firmware_upgrade_defaults_to_the_client_adom(self):
        self.client.upgrade(
            fortigate="DK-T10-FG1", switch_id=self.serial, image="7.6.8-b1164"
        )

        self.assertEqual(
            self.client.post.call_args.kwargs["params"]["data"]["adom"],
            "Unicorn-Offices",
        )

    def test_rename_resolves_existing_key_by_serial(self):
        self.client.update_on_fortigate(
            name="DK-T10-SW4", switch_id=self.serial, fortigate="DK-T10-FG1"
        )

        self.assertEqual(
            self.client.post.call_args_list[0].kwargs,
            {
                "method": "get",
                "params": {"url": self.base_url, "filter": ["sn", "==", self.serial]},
            },
        )
        self.assertEqual(
            self.client.post.call_args_list[-1].kwargs,
            {
                "method": "update",
                "params": {
                    "url": self.base_url + "/DK-T10-SW3",
                    "data": {"switch-id": "DK-T10-SW4"},
                },
            },
        )

    def test_initial_serial_named_switch_can_be_renamed(self):
        self.existing["data"][0]["switch-id"] = self.serial

        self.client.update_on_fortigate(
            name="DK-T10-SW3", switch_id=self.serial, fortigate="DK-T10-FG1"
        )

        self.assertEqual(
            self.client.post.call_args.kwargs["params"],
            {
                "url": self.base_url + "/" + self.serial,
                "data": {"switch-id": "DK-T10-SW3"},
            },
        )

    def test_interfaces_are_found_by_serial_after_rename(self):
        response = self.client.interfaces(switch_id=self.serial, fortigate="DK-T10-FG1")

        self.assertEqual(response["data"]["switch-id"], "DK-T10-SW3")
        self.client.post.assert_called_once_with(
            method="get",
            params={"url": self.base_url, "filter": ["sn", "==", self.serial]},
        )

    def test_port_updates_and_deletion_use_resolved_hostname(self):
        for operation, method, data in [
            ("interfaces_update", "update", {"ports": [{"port-name": "port1"}]}),
            ("delete_on_fortigate", "delete", {}),
        ]:
            with self.subTest(operation=operation):
                self.client.post = Mock(side_effect=[self.existing, self.success])
                kwargs = {"switch_id": self.serial, "fortigate": "DK-T10-FG1"}
                if operation == "interfaces_update":
                    kwargs["ports"] = data["ports"]
                getattr(self.client, operation)(**kwargs)
                expected = {"url": self.base_url + "/DK-T10-SW3"}
                if data:
                    expected["data"] = data
                self.client.post.assert_called_with(method=method, params=expected)

    def test_missing_or_ambiguous_serial_prevents_mutation(self):
        for records in [[], self.existing["data"] * 2]:
            with self.subTest(records=records):
                self.client.post = Mock(
                    return_value={
                        "status": {"code": 0},
                        "data": records,
                    }
                )
                response = self.client.update_on_fortigate(
                    name="DK-T10-SW4", switch_id=self.serial, fortigate="DK-T10-FG1"
                )
                self.assertNotEqual(response["status"]["code"], 0)
                self.assertEqual(self.client.post.call_count, 1)

    def test_lookup_failure_is_returned_without_mutation(self):
        failure = {"status": {"code": -11, "message": "No permission"}}
        self.client.post = Mock(return_value=failure)

        response = self.client.update_on_fortigate(
            name="DK-T10-SW4", switch_id=self.serial, fortigate="DK-T10-FG1"
        )

        self.assertEqual(response, failure)
        self.assertEqual(self.client.post.call_count, 1)

    def test_custom_vdom_is_used_for_lookup_and_update(self):
        self.client.update_on_fortigate(
            name="DK-T10-SW4",
            switch_id=self.serial,
            fortigate="DK-T10-FG1",
            vdom="office",
            description="Access switch",
        )

        for request in self.client.post.call_args_list:
            self.assertIn("/vdom/office/", request.kwargs["params"]["url"])
        self.assertEqual(
            self.client.post.call_args.kwargs["params"]["data"],
            {"switch-id": "DK-T10-SW4", "description": "Access switch"},
        )

    def test_adom_update_resolves_serial_and_uses_switch_id(self):
        self.client.update_in_adom(
            name="DK-T10-SW4", switch_id=self.serial, fortigate="DK-T10-FG1"
        )

        self.client.post.assert_called_with(
            method="update",
            params={
                "url": "/pm/config/adom/Unicorn-Offices/obj/fsp/managed-switch/DK-T10-SW3",
                "data": {"switch-id": "DK-T10-SW4"},
                "scope member": [{"name": "DK-T10-FG1", "vdom": "root"}],
            },
        )

    def test_adom_creation_uses_schema_identity_fields(self):
        self.client.add_to_adom(
            name="DK-T10-SW3",
            switch_id=self.serial,
            fortigate="DK-T10-FG1",
            platform="FortiSwitch-148F-FPOE",
        )

        data = self.client.post.call_args.kwargs["params"]["data"]
        self.assertEqual(data["switch-id"], "DK-T10-SW3")
        self.assertEqual(data["sn"], self.serial)
        self.assertNotIn("name", data)

    def test_single_adom_lookup_finds_a_renamed_switch_by_serial(self):
        response = self.client.all(switch_id=self.serial, fortigate="DK-T10-FG1")

        self.client.post.assert_called_once_with(
            method="get",
            params={
                "url": "/pm/config/adom/Unicorn-Offices/obj/fsp/managed-switch",
                "scope member": [{"name": "DK-T10-FG1", "vdom": "root"}],
            },
        )
        self.assertEqual(response["data"]["switch-id"], "DK-T10-SW3")

    def test_adom_missing_or_ambiguous_serial_prevents_mutation(self):
        for records in [[], self.existing["data"] * 2]:
            with self.subTest(records=records):
                self.client.post = Mock(
                    return_value={"status": {"code": 0}, "data": records}
                )

                response = self.client.update_in_adom(
                    name="DK-T10-SW4", switch_id=self.serial, fortigate="DK-T10-FG1"
                )

                self.assertNotEqual(response["status"]["code"], 0)
                self.assertEqual(self.client.post.call_count, 1)

    def test_adom_deletion_uses_current_hostname(self):
        self.client.delete_in_adom(switch_id=self.serial, fortigate="DK-T10-FG1")

        self.client.post.assert_called_with(
            method="delete",
            params={
                "url": "/pm/config/adom/Unicorn-Offices/obj/fsp/managed-switch/DK-T10-SW3",
                "scope member": [{"name": "DK-T10-FG1", "vdom": "root"}],
            },
        )
