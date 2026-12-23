from typing import Mapping, Optional, Tuple, Union

import requests

from pyfortimanager.core.errors import (
    FortiManagerAPIError,
    FortiManagerConnectionError,
    FortiManagerError,
    FortiManagerHTTPError,
    FortiManagerProtocolError,
)
from pyfortimanager.core.transport import FortiManagerTransport
from pyfortimanager.models.adoms import ADOMs
from pyfortimanager.models.cli_template_groups import CLI_Template_Groups
from pyfortimanager.models.device_groups import Device_Groups
from pyfortimanager.models.fortiaps import FortiAPs
from pyfortimanager.models.fortiaps_proxy import FortiAPs_Proxy
from pyfortimanager.models.fortigates import FortiGates
from pyfortimanager.models.fortigates_proxy import FortiGates_Proxy
from pyfortimanager.models.fortiswitches import FortiSwitches
from pyfortimanager.models.fortiswitches_proxy import FortiSwitches_Proxy
from pyfortimanager.models.install_wizard import Install_Wizard
from pyfortimanager.models.metadata_variables import MetadataVariables
from pyfortimanager.models.policy_packages import Policy_Packages
from pyfortimanager.models.radius_servers import RADIUS_Servers
from pyfortimanager.models.scripts import Scripts
from pyfortimanager.models.sdwan_templates import SDWAN_Templates
from pyfortimanager.models.system import System


class Api:
    """Client for FortiManager JSON-RPC APIs using a REST API admin token."""

    def __init__(
        self,
        host: str,
        token: str,
        adom: str = "root",
        verify: Union[bool, str] = True,
        proxy_timeout: int = 60,
        timeout: Union[float, Tuple[float, float]] = 30.0,
        retries: int = 2,
        proxies: Optional[Mapping[str, str]] = None,
        headers: Optional[Mapping[str, str]] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        """Create a client.

        Args:
            host: FortiManager base URL, including ``https://``.
            token: API key for a FortiManager REST API administrator.
            adom: Default ADOM for resource methods.
            verify: TLS verification setting or CA bundle path.
            proxy_timeout: Default timeout for requests proxied to managed devices.
            timeout: HTTP connect/read timeout in seconds.
            retries: Retries for read-only JSON-RPC ``get`` requests.
            proxies: Optional mapping of schemes to proxy URLs.
            headers: Additional HTTP headers.
            session: Optional caller-owned ``requests.Session`` for customization.
        """
        if proxy_timeout <= 0:
            raise ValueError("proxy_timeout must be greater than zero")

        self.host = host
        self.token = token
        self.adom = adom
        self.verify = verify
        self.proxy_timeout = proxy_timeout
        self._transport = FortiManagerTransport(
            host=self.host,
            token=token,
            verify=verify,
            timeout=timeout,
            retries=retries,
            proxies=proxies,
            headers=headers,
            session=session,
        )

    def close(self) -> None:
        """Close the client and release its owned HTTP resources."""
        self._transport.close()

    def __enter__(self) -> "Api":
        return self

    def __exit__(self, _exc_type, _exc_value, _traceback) -> None:
        self.close()

    def _get_proxy_timeout(self, timeout: Optional[int]) -> int:
        resolved_timeout = self.proxy_timeout if timeout is None else timeout
        if resolved_timeout <= 0:
            raise ValueError("proxy timeout must be greater than zero")
        return resolved_timeout

    @property
    def adoms(self) -> ADOMs:
        """Endpoints related to ADOM management."""
        return ADOMs(api=self)

    @property
    def cli_template_groups(self) -> CLI_Template_Groups:
        """Endpoints related to CLI Template Groups."""
        return CLI_Template_Groups(api=self)

    @property
    def device_groups(self) -> Device_Groups:
        """Endpoints related to Device Groups."""
        return Device_Groups(api=self)

    @property
    def fortiaps_proxy(self) -> FortiAPs_Proxy:
        """Endpoints related to FortiAP proxy calls on a FortiGate."""
        return FortiAPs_Proxy(api=self)

    @property
    def fortiaps(self) -> FortiAPs:
        """Endpoints related to FortiAP management."""
        return FortiAPs(api=self)

    @property
    def fortigates_proxy(self) -> FortiGates_Proxy:
        """Endpoints related to proxy calls on a FortiGate."""
        return FortiGates_Proxy(api=self)

    @property
    def fortigates(self) -> FortiGates:
        """Endpoints related to FortiGate management."""
        return FortiGates(api=self)

    @property
    def fortiswitches_proxy(self) -> FortiSwitches_Proxy:
        """Endpoints related to FortiSwitch proxy calls on a FortiGate."""
        return FortiSwitches_Proxy(api=self)

    @property
    def fortiswitches(self) -> FortiSwitches:
        """Endpoints related to FortiSwitch management."""
        return FortiSwitches(api=self)

    @property
    def install_wizard(self) -> Install_Wizard:
        """Endpoints related to the Install Wizard."""
        return Install_Wizard(api=self)

    @property
    def metadata_variables(self) -> MetadataVariables:
        """Endpoints related to Metadata Variables."""
        return MetadataVariables(api=self)

    @property
    def policy_packages(self) -> Policy_Packages:
        """Endpoints related to Policy Packages."""
        return Policy_Packages(api=self)

    @property
    def radius_servers(self) -> RADIUS_Servers:
        """Endpoints related to RADIUS_Servers."""
        return RADIUS_Servers(api=self)

    @property
    def scripts(self) -> Scripts:
        """Endpoints related to Scripts."""
        return Scripts(api=self)

    @property
    def sdwan_templates(self) -> SDWAN_Templates:
        """Endpoints related to SD-WAN Templates."""
        return SDWAN_Templates(api=self)

    @property
    def system(self) -> System:
        """Endpoints related to the FortiManager system."""
        return System(api=self)


__all__ = [
    "Api",
    "FortiManagerAPIError",
    "FortiManagerConnectionError",
    "FortiManagerError",
    "FortiManagerHTTPError",
    "FortiManagerProtocolError",
]
