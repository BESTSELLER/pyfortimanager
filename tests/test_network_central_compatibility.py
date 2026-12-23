import unittest
from unittest.mock import Mock

import requests

from pyfortimanager import Api, FortiManagerError, FortiManagerProtocolError
from pyfortimanager.core.responses import first_result, inventory, require_success


class NetworkCentralCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.api = Api("https://fmg.example", "token", adom="office", retries=0)
        self.addCleanup(self.api.close)
        self.switches = self.api.fortiswitches
        self.switches.post = Mock()
        self.serial = "SW123"
        self.device_url = "/pm/config/device/FG1/vdom/root/switch-controller/managed-switch"
        self.adom_url = "/pm/config/adom/office/obj/fsp/managed-switch"
        self.switch = {"sn": self.serial, "switch-id": "old/name", "ports": []}
        self.success = {"status": {"code": 0}, "data": [self.switch]}

    def test_switch_creation_separates_name_from_serial(self):
        self.switches.add_to_fortigate(name="SW1", switch_id=self.serial, fortigate="FG1")
        self.assertEqual(
            self.switches.post.call_args.kwargs["params"]["data"],
            {
                "switch-id": "SW1",
                "sn": self.serial,
            },
        )
        self.switches.add_to_adom(
            name="SW1", switch_id=self.serial, fortigate="FG1", platform="FSW"
        )
        data = self.switches.post.call_args.kwargs["params"]["data"]
        self.assertEqual((data["switch-id"], data["sn"]), ("SW1", self.serial))
        self.assertNotIn("name", data)

    def test_switch_operations_resolve_serial_before_mutating(self):
        operations = [
            ("update_on_fortigate", {"name": "new"}, "update", self.device_url),
            ("interfaces_update", {"ports": []}, "update", self.device_url),
            ("delete_on_fortigate", {}, "delete", self.device_url),
            ("update_in_adom", {"name": "new"}, "update", self.adom_url),
            ("delete_in_adom", {}, "delete", self.adom_url),
        ]
        for operation, extra, method, base in operations:
            with self.subTest(operation=operation):
                self.switches.post.reset_mock()
                self.switches.post.side_effect = [self.success, {"status": {"code": 0}}]
                getattr(self.switches, operation)(switch_id=self.serial, fortigate="FG1", **extra)
                self.assertEqual(self.switches.post.call_count, 2)
                write = self.switches.post.call_args.kwargs
                self.assertEqual(write["method"], method)
                self.assertEqual(write["params"]["url"], base + "/old%2Fname")

    def test_missing_ambiguous_or_malformed_switch_prevents_mutation(self):
        for records in ([], [self.switch, self.switch], [None], [{"sn": self.serial}]):
            with self.subTest(records=records):
                self.switches.post.reset_mock()
                self.switches.post.side_effect = None
                self.switches.post.return_value = {"status": {"code": 0}, "data": records}
                result = self.switches.update_on_fortigate(
                    switch_id=self.serial, fortigate="FG1", name="new"
                )
                self.assertNotEqual(result["status"]["code"], 0)
                self.switches.post.assert_called_once()

    def test_lookup_failure_is_returned_without_mutation(self):
        failure = {"status": {"code": -11, "message": "No permission"}}
        self.switches.post.return_value = failure
        self.assertEqual(
            self.switches.delete_in_adom(switch_id=self.serial, fortigate="FG1"),
            failure,
        )
        self.switches.post.assert_called_once()

    def test_switch_lookup_and_adom_firmware(self):
        self.switches.post.return_value = self.success
        result = self.switches.interfaces(switch_id=self.serial, fortigate="FG1")
        self.assertEqual(result["data"], self.switch)
        self.assertEqual(
            self.switches.post.call_args.kwargs["params"]["filter"], ["sn", "==", self.serial]
        )
        for resource, key in ((self.switches, "switch_id"), (self.api.fortiaps, "wtp_id")):
            with self.subTest(key=key):
                resource.post = Mock()
                resource.upgrade(fortigate="FG1", image="image", adom="other", **{key: self.serial})
                self.assertEqual(resource.post.call_args.kwargs["params"]["data"]["adom"], "other")
                resource.upgrade(fortigate="FG1", image="image", **{key: self.serial})
                self.assertEqual(resource.post.call_args.kwargs["params"]["data"]["adom"], "office")

    def test_ipsec_endpoints_and_proxy_timeout(self):
        gates = self.api.fortigates
        gates.post = Mock()
        for phase in (1, 2):
            getattr(gates, f"ipsec_phase{phase}_interfaces")(fortigate="FG1", vdom="corp")
            self.assertEqual(
                gates.post.call_args.kwargs["params"]["url"],
                f"/pm/config/device/FG1/vdom/corp/vpn/ipsec/phase{phase}-interface",
            )
        proxy = self.api.fortigates_proxy
        proxy.post = Mock()
        proxy.ipsec_status(fortigate="FG1", adom="other", vdom="corp", timeout=12)
        data = proxy.post.call_args.kwargs["params"]["data"]
        self.assertEqual(data["target"], ["/adom/other/device/FG1"])
        self.assertEqual(data["timeout"], 12)
        self.assertEqual(data["resource"], "/api/v2/monitor/vpn/ipsec?vdom=corp")

    def test_switch_primary_ipv4_handles_both_response_shapes(self):
        proxy = self.api.fortiswitches_proxy
        record = {"sn": self.serial, "connecting_from": "192.0.2.1"}
        proxy.post = Mock()
        for results in ([record], [{"data": [record]}]):
            with self.subTest(results=results):
                proxy.post.return_value = {"data": [{"response": {"results": results}}]}
                self.assertEqual(
                    proxy.get_primary_ipv4_value(switch_id=self.serial, fortigate="FG1"),
                    "192.0.2.1",
                )
                data = proxy.post.call_args.kwargs["params"]["data"]
                self.assertEqual(data["timeout"], 60)
                self.assertEqual(data["target"], ["/adom/office/device/FG1"])

    def test_fortigate_global_and_default_adom_queries(self):
        gates = self.api.fortigates
        gates.post = Mock()
        gates.all()
        self.assertEqual(gates.post.call_args.kwargs["params"]["url"], "/dvmdb/adom/office/device")
        gates.all(all_adoms=True, fortigate="FG1")
        self.assertEqual(gates.post.call_args.kwargs["params"]["url"], "/dvmdb/device/FG1")
        with self.assertRaises(ValueError):
            gates.all(adom="office", all_adoms=True)

    def test_response_validation_and_operation_failures(self):
        self.assertTrue(issubclass(FortiManagerError, requests.RequestException))
        self.assertEqual(inventory({"status": {"code": 0}}, allow_missing=True), [])
        for result in (
            None,
            {},
            {"status": {"code": False}},
            {"status": {"code": 0}, "data": None},
        ):
            with self.subTest(result=result), self.assertRaises(FortiManagerError):
                inventory(result, allow_missing=True)
        with self.assertRaises(FortiManagerError):
            require_success({"status": {"code": -1, "message": "failed"}})
        with self.assertRaises(FortiManagerError):
            first_result({"result": [{"status": {"code": False}}]})

    def test_transport_rejects_malformed_status_without_hiding_operation_errors(self):
        session = Mock()
        response = session.post.return_value
        response.status_code = 200
        api = Api("https://fmg.example", "token", session=session, retries=0)
        self.addCleanup(api.close)
        response.json.return_value = {"result": [{"status": {"code": False}}]}
        with self.assertRaises(FortiManagerProtocolError):
            api.system.status()
        failure = {"status": {"code": -3, "message": "Object does not exist"}}
        response.json.return_value = {"result": [failure]}
        self.assertEqual(api.system.status(), failure)

    def test_switch_update_uses_transport_for_lookup_then_write(self):
        session = Mock()
        lookup = Mock(status_code=200)
        lookup.json.return_value = {"result": [self.success]}
        updated = Mock(status_code=200)
        updated.json.return_value = {"result": [{"status": {"code": 0}}]}
        session.post.side_effect = [lookup, updated]
        api = Api("https://fmg.example", "token", session=session, retries=0)
        self.addCleanup(api.close)

        result = api.fortiswitches.update_on_fortigate(
            switch_id=self.serial, fortigate="FG1", name="new"
        )

        self.assertEqual(result["status"]["code"], 0)
        self.assertEqual(session.post.call_count, 2)
        first, second = session.post.call_args_list
        self.assertEqual(first.kwargs["json"]["method"], "get")
        self.assertEqual(second.kwargs["json"]["method"], "update")
        params = second.kwargs["json"]["params"][0]
        self.assertEqual(params["url"], self.device_url + "/old%2Fname")
        self.assertEqual(params["data"], {"switch-id": "new"})


if __name__ == "__main__":
    unittest.main()
