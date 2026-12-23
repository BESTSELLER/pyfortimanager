from __future__ import annotations

from ..core.fortimanager import FortiManager


class FortiSwitches_Proxy(FortiManager):
    """API class for proxy calls to FortiSwitches. Send and receive API calls to/from an online FortiGate."""

    def all(
        self,
        fortigate: str,
        switch_id: str | None = None,
        adom: str | None = None,
        timeout: int | None = None,
    ):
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
                "resource": "/api/v2/monitor/switch-controller/managed-switch/status",
            },
        }

        if switch_id:
            params["data"]["resource"] += f"?mkey={switch_id}"

        return self.post(method="exec", params=params)

    def authorize(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str | None = None,
        timeout: int | None = None,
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

        return self._set_admin(
            switch_id, fortigate, vdom, adom, timeout, admin="enable"
        )

    def deauthorize(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str | None = None,
        timeout: int | None = None,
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

        return self._set_admin(
            switch_id, fortigate, vdom, adom, timeout, admin="discovered"
        )

    def _set_admin(self, switch_id, fortigate, vdom, adom, timeout, *, admin):
        params = {
            "url": "/sys/proxy/json",
            "data": {
                "target": [f"/adom/{adom or self.api.adom}/device/{fortigate}"],
                "action": "post",
                "payload": {"vdom": vdom, "mkey": switch_id, "admin": admin},
                "timeout": timeout or self.api.proxy_timeout,
                "resource": "/api/v2/monitor/switch-controller/managed-switch/update",
            },
        }

        return self.post(method="exec", params=params)

    def restart(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str | None = None,
        timeout: int | None = None,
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
                "timeout": timeout or self.api.proxy_timeout,
                "resource": "/api/v2/monitor/switch-controller/managed-switch/restart",
            },
        }

        return self.post(method="exec", params=params)

    def get_primary_ipv4(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str | None = None,
        timeout: int | None = None,
    ):
        """Get managed-switch status via proxy (contains connecting_from)."""

        return self.post(
            method="exec",
            params={
                "url": "/sys/proxy/json",
                "data": {
                    "target": [f"/adom/{adom or self.api.adom}/device/{fortigate}"],
                    "action": "get",
                    "timeout": timeout or self.api.proxy_timeout,
                    "resource": "/api/v2/monitor/switch-controller/managed-switch/status",
                },
            },
        )

    def get_primary_ipv4_value(
        self,
        switch_id: str,
        fortigate: str,
        vdom: str = "root",
        adom: str | None = None,
        timeout: int | None = None,
    ):
        """Return the FortiSwitch management IPv4 (connecting_from) if present."""

        response = self.get_primary_ipv4(
            switch_id=switch_id,
            fortigate=fortigate,
            vdom=vdom,
            adom=adom,
            timeout=timeout,
        )

        proxy = response.get("data", [{}])[0].get("response", {})
        records = proxy.get("results", [])
        if records and isinstance(records[0], dict) and "data" in records[0]:
            records = records[0].get("data", [])

        for record in records:
            if record.get("sn") == switch_id or record.get("serial") == switch_id:
                return record.get("connecting_from")
        return None
