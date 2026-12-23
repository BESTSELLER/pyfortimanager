from typing import Any, Optional

from pyfortimanager.core.errors import FortiManagerProtocolError
from pyfortimanager.core.fortimanager import FortiManager


class FortiSwitches_Proxy(FortiManager):
    """API class for proxy calls to FortiSwitches. Send and receive API calls to/from an online FortiGate."""

    def get_primary_ipv4_value(
        self,
        switch_id: str,
        fortigate: str,
        adom: Optional[str] = None,
        timeout: Optional[int] = None,
    ) -> Optional[str]:
        """Return the management IPv4 address for a switch, if present."""
        response = self.all(
            fortigate=fortigate,
            switch_id=switch_id,
            adom=adom,
            timeout=timeout,
        )

        if not isinstance(response, dict) or not isinstance(response.get("data"), list):
            raise FortiManagerProtocolError("FortiSwitch proxy response has invalid data")

        for device_result in response["data"]:
            if not isinstance(device_result, dict):
                raise FortiManagerProtocolError("FortiSwitch proxy response has invalid data")
            proxy_response = device_result.get("response")
            if not isinstance(proxy_response, dict):
                raise FortiManagerProtocolError("FortiSwitch proxy response has invalid data")
            results = proxy_response.get("results")
            if not isinstance(results, list):
                raise FortiManagerProtocolError("FortiSwitch proxy response has invalid results")

            for result in results:
                if not isinstance(result, dict):
                    raise FortiManagerProtocolError(
                        "FortiSwitch proxy response has invalid results"
                    )
                records: Any = result.get("data", [result])
                if not isinstance(records, list) or not all(
                    isinstance(record, dict) for record in records
                ):
                    raise FortiManagerProtocolError(
                        "FortiSwitch proxy response has invalid records"
                    )

                for record in records:
                    if record.get("sn") == switch_id or record.get("serial") == switch_id:
                        address = record.get("connecting_from")
                        if address is not None and not isinstance(address, str):
                            raise FortiManagerProtocolError(
                                "FortiSwitch management address is invalid"
                            )
                        return address
        return None

    def all(self, fortigate: str, switch_id: str = None, adom: str = None, timeout: int = None):
        """Retrieves a list of all or a single managed FortiSwitches on the FortiGate.

        Args:
            fortigate (str): Name of the FortiGate.
            switch_id (str, optional): Serial number of a specific FortiSwitch.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.
            timeout (int, optional): How long to wait for the FortiGate to respond. Defaults to the proxy_timeout set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": "/sys/proxy/json",
            "data": {
                "target": [f"/adom/{adom or self.api.adom}/device/{fortigate}"],
                "action": "get",
                "timeout": self.api._get_proxy_timeout(timeout),
                "resource": "/api/v2/monitor/switch-controller/managed-switch/status",
            },
        }

        # Optional fields
        if switch_id:
            params["data"]["resource"] += f"?mkey={switch_id}"

        return self.post(method="exec", params=params)

    def authorize(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str = None,
        timeout: int = None,
    ):
        """Authorizes a FortiSwitch on the FortiGate.

        Args:
            switch_id (str): Serial number of the FortiSwitch to authorize.
            fortigate (str): Name of the FortiGate.
            vdom (str): Name of the virtual domain for the FortiGate.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.
            timeout (int, optional): How long to wait for the FortiGate to respond. Defaults to the proxy_timeout set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": "/sys/proxy/json",
            "data": {
                "target": [f"/adom/{adom or self.api.adom}/device/{fortigate}"],
                "action": "post",
                "payload": {"vdom": vdom, "mkey": switch_id, "admin": "enable"},
                "timeout": self.api._get_proxy_timeout(timeout),
                "resource": "/api/v2/monitor/switch-controller/managed-switch/update",
            },
        }

        return self.post(method="exec", params=params)

    def deauthorize(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str = None,
        timeout: int = None,
    ):
        """Deauthorizes a FortiSwitch on the FortiGate.

        Args:
            switch_id (str): Serial number of the FortiSwitch to deauthorize.
            fortigate (str): Name of the FortiGate.
            vdom (str): Name of the virtual domain for the FortiGate.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.
            timeout (int, optional): How long to wait for the FortiGate to respond. Defaults to the proxy_timeout set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": "/sys/proxy/json",
            "data": {
                "target": [f"/adom/{adom or self.api.adom}/device/{fortigate}"],
                "action": "post",
                "payload": {"vdom": vdom, "mkey": switch_id, "admin": "discovered"},
                "timeout": self.api._get_proxy_timeout(timeout),
                "resource": "/api/v2/monitor/switch-controller/managed-switch/update",
            },
        }

        return self.post(method="exec", params=params)

    def restart(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str = None,
        timeout: int = None,
    ):
        """Restarts a FortiSwitch.

        Args:
            switch_id (str): Serial number of the FortiSwitch to restart.
            fortigate (str): Name of the FortiGate.
            vdom (str): Name of the virtual domain for the FortiGate.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.
            timeout (int, optional): How long to wait for the FortiGate to respond. Defaults to the proxy_timeout set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": "/sys/proxy/json",
            "data": {
                "target": [f"/adom/{adom or self.api.adom}/device/{fortigate}"],
                "action": "post",
                "payload": {
                    "vdom": vdom,
                    "mkey": switch_id,
                },
                "timeout": self.api._get_proxy_timeout(timeout),
                "resource": "/api/v2/monitor/switch-controller/managed-switch/restart",
            },
        }

        return self.post(method="exec", params=params)
