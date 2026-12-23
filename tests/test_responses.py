import unittest

from pyfortimanager.core.responses import (
    FortiManagerError,
    first_result,
    inventory,
)


class TestResponses(unittest.TestCase):
    def test_first_result_returns_successful_result(self):
        result = {"status": {"code": 0, "message": "OK"}, "data": [{"id": 42}]}

        self.assertEqual(first_result({"result": [result]}), result)

    def test_first_result_rejects_malformed_envelopes_and_status(self):
        for payload in (
            None,
            {},
            {"result": []},
            {"result": [{"status": {"code": False}}]},
        ):
            with self.subTest(payload=payload), self.assertRaises(FortiManagerError):
                first_result(payload)

    def test_inventory_allows_omitted_data_only_when_requested(self):
        result = {"status": {"code": 0}}

        self.assertEqual(inventory(result, allow_missing=True), [])
        with self.assertRaises(FortiManagerError):
            inventory(result)

    def test_inventory_rejects_explicit_null_and_non_object_rows(self):
        for data in (None, ["not an object"]):
            with self.subTest(data=data), self.assertRaises(FortiManagerError):
                inventory({"status": {"code": 0}, "data": data})


if __name__ == "__main__":
    unittest.main()
