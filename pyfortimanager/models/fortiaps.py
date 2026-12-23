from pyfortimanager.core.fortimanager import FortiManager


class FortiAPs(FortiManager):
    """API class for FortiAPs.
    """

    def all(self, fortigate: str = None, vdom: str = "root", wtp_id: str = None, adom: str = None):
        """Retrieves all FortiAPs or a single FortiAP from a FortiGate.

        Args:
            fortigate (str, optional): Optional name of a specific FortiGate.
            vdom (str): Name of the virtual domain for the FortiGate.
            wtp_id (str, optional): Optional serial number of a specific FortiAP. Note: FortiGate is required to use this filter.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/adom/{adom or self.api.adom}/obj/wireless-controller/wtp",
            "scope member": [
                {
                    "name": "All_FortiGate"
                }
            ]
        }

        # Optional fields
        if fortigate:
            params['scope member'][0]['name'] = fortigate
            params['scope member'][0]['vdom'] = vdom

            # To use wtp_id, we must provide fortigate aswell.
            if wtp_id:
                params['url'] += f"/{wtp_id}"

        return self.post(method="get", params=params)

    def all_with_hostname(self, fortigate: str, vdom: str = "root", wtp_id: str = None):
        """
        Retrieves FortiAPs directly from the FortiGate device config.
        This includes real hostname (AP name field).

        Args:
            fortigate (str): Name of the FortiGate device (required).
            vdom (str): Name of the virtual domain. Default is 'root'.
            wtp_id (str, optional): Serial number of a specific AP.

        Returns:
            dict: JSON data from the FortiGate device.
        """
        if not fortigate:
            raise ValueError("Fortigate name is required.")

        # Base URL
        url = f"/pm/config/device/{fortigate}/vdom/{vdom}/wireless-controller/wtp"

        # Append specific AP if needed
        if wtp_id:
            url += f"/{wtp_id}"

        return self.post(method="get", params={"url": url})

    def upgrade(self, fortigate: str, wtp_id: str, image: str, adom: str = None):
        """Updates the firmware of a specific FortiAP.

        Args:
            fortigate (str): Name of the FortiGate.
            wtp_id (str): Serial number of the FortiAP.
            image (str): Support version with a build number. e.g., 6.4.12-b2060.
            adom (str, optional): ADOM containing the FortiGate. Defaults to the client ADOM.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": "/um/image/upgrade/ext",
            "data": {
                "adom": adom or self.api.adom,
                "create_task": "enable",
                "devices": [
                    {
                        "controllers": [
                            {
                                "id": wtp_id,
                                "image": image
                            }
                        ],
                        "name": fortigate
                    }
                ],
                "flags": 0
            }
        }

        return self.post(method="exec", params=params)

    def refresh(self, fortigates: list, adom: str = None):
        """Refreshes all FortiAPs from one or more FortiGates.

        Args:
            fortigates (list): List of FortiGate OID's to refresh. Example: [60123, 601234]
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": "/deployment/get/controller/status",
            "data": {
                "adom": adom or self.api.adom,
                "ctype": 1,
                "device": fortigates,
                "options": 3,
                "resync": 1
            }
        }

        return self.post(method="exec", params=params)

    def profiles(self, name: str = None, adom: str = None):
        """Retrieves a list of all AP profiles or a single AP profile.

        Args:
            name (str): Name of a specific AP profile.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/adom/{adom or self.api.adom}/obj/wireless-controller/wtp-profile"
        }

        if name:
            params['url'] += f"/{name}"

        return self.post(method="get", params=params)

    def add_to_adom(self, name: str, wtp_id: str, fortigate: str, vdom: str = "root", wtp_profile: str = None, prefer_img_ver: str = None, description: str = None, adom: str = None):
        """Adds a new FortiAP as a model device in the FortiAP Manager (ADOM).

        Args:
            name (str): Name of the FortiAP.
            wtp_id (str): Serial number of the FortiAP.
            fortigate (str): Name of the FortiGate connected to the FortiAP.
            vdom (str): Name of the virtual domain for the FortiGate.
            wtp_profile (str, optional): Name of the AP profile used for this AP.
            prefer_img_ver (str, optional): Enforce the firmware version of the FortiAP. Ex. 7.2.3-b0365.
            description (str, optional): Description of the FortiAP.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/adom/{adom or self.api.adom}/obj/wireless-controller/wtp",
            "data": {
                "name": name,
                "wtp-id": wtp_id,
                "_is-model": 1,
            },
            "scope member": [
                {
                    "name": fortigate,
                    "vdom": vdom
                }
            ]
        }

        # Optional fields
        if wtp_profile:
            params['data']['wtp-profile'] = wtp_profile

        if prefer_img_ver:
            params['data']['_prefer-img-ver'] = prefer_img_ver

        if description:
            params['data']['location'] = description

        return self.post(method="add", params=params)

    def add_to_fortigate(self, name: str, wtp_id: str, fortigate: str, vdom: str = "root", wtp_profile: str = None, prefer_img_ver: str = None, description: str = None):
        """Adds a new FortiAP as a model device on the FortiGate in the FortiAP Manager.

        Args:
            name (str): Name of the FortiAP.
            wtp_id (str): Serial number of the FortiAP.
            fortigate (str): Name of the FortiGate connected to the FortiAP.
            vdom (str): Name of the virtual domain for the FortiGate.
            wtp_profile (str, optional): Name of the AP profile used for this AP.
            prefer_img_ver (str, optional): Enforce the firmware version of the FortiAP. Ex. 7.2.3-b0365.
            description (str, optional): Description of the FortiAP.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/device/{fortigate}/vdom/{vdom}/wireless-controller/wtp",
            "data": {
                "name": name,
                "wtp-id": wtp_id
            }
        }

        # Optional fields
        if wtp_profile:
            params['data']['wtp-profile'] = wtp_profile

        if prefer_img_ver:
            params['data']['_prefer-img-ver'] = prefer_img_ver

        if description:
            params['data']['location'] = description

        return self.post(method="add", params=params)

    def update_in_adom(self, wtp_id: str, fortigate: str, vdom: str = "root", name: str = None, wtp_profile: str = None, description: str = None, adom: str = None):
        """Updates a FortiAP in the FortiAP Manager (ADOM).

        Args:
            wtp_id (str): Serial number of the FortiAP to update.
            fortigate (str): Name of the FortiGate connected to the FortiAP.
            vdom (str): Name of the virtual domain for the FortiGate.
            name (str, optional): Name of the FortiAP.
            wtp_profile (str, optional): Name of the AP profile used for this AP.
            description (str, optional): Description of the FortiAP.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/adom/{adom or self.api.adom}/obj/wireless-controller/wtp/{wtp_id}",
            "data": {
                "wtp-id": wtp_id
            },
            "scope member": [
                {
                    "name": fortigate,
                    "vdom": vdom
                }
            ]
        }

        # Optional fields
        if name:
            params['data']['name'] = name

        if wtp_profile:
            params['data']['wtp-profile'] = wtp_profile

        if description:
            params['data']['location'] = description

        return self.post(method="update", params=params)

    def update_on_fortigate(self, wtp_id: str, fortigate: str, vdom: str = "root", name: str = None, wtp_profile: str = None, description: str = None):
        """Updates a FortiAP on the FortiGate in the FortiAP Manager.

        Args:
            wtp_id (str): Serial number of the FortiAP to update.
            fortigate (str): Name of the FortiGate connected to the FortiAP.
            vdom (str): Name of the virtual domain for the FortiGate.
            name (str, optional): Name of the FortiAP.
            wtp_profile (str, optional): Name of the AP profile used for this AP.
            description (str, optional): Description of the FortiAP.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/device/{fortigate}/vdom/{vdom}/wireless-controller/wtp",
            "data": {
                "wtp-id": wtp_id
            },
            "filter": [
                "wtp-id",
                "==",
                wtp_id
            ]
        }

        # Optional fields
        if name:
            params['data']['name'] = name

        if wtp_profile:
            params['data']['wtp-profile'] = wtp_profile

        if description:
            params['data']['location'] = description

        return self.post(method="update", params=params)

    def delete_in_adom(self, wtp_id: str, fortigate: str, vdom: str = "root", adom: str = None):
        """Deletes a FortiAP in the FortiAP Manager (ADOM).

        Args:
            wtp_id (str): Serial number of the FortiAP to delete.
            fortigate (str): Name of the FortiGate connected to the FortiAP.
            vdom (str): Name of the virtual domain for the FortiGate.
            adom (str): Name of the ADOM. Defaults to the ADOM set when the API was instantiated.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/adom/{adom or self.api.adom}/obj/wireless-controller/wtp/{wtp_id}",
            "scope member": [
                {
                    "name": fortigate,
                    "vdom": vdom
                }
            ],
        }

        return self.post(method="delete", params=params)

    def delete_on_fortigate(self, wtp_id: str, fortigate: str, vdom: str = "root"):
        """Deletes a FortiAP on the FortiGate in the FortiAP Manager.

        Args:
            wtp_id (str): Serial number of the FortiAP to delete.
            fortigate (str): Name of the FortiGate connected to the FortiAP.
            vdom (str): Name of the virtual domain for the FortiGate.

        Returns:
            dict: JSON data.
        """

        params = {
            "url": f"/pm/config/device/{fortigate}/vdom/{vdom}/wireless-controller/wtp/{wtp_id}",
        }

        return self.post(method="delete", params=params)

    def check_status(self, wtp_id: str, fortigate: str, vdom: str = "root", adom: str = None) -> bool:
        """Checks if a FortiAP is online.
    
        Args:
            wtp_id (str): Serial number or MAC address of the FortiAP.
            fortigate (str): Name of the FortiGate managing the FortiAP.
            vdom (str): Virtual domain name. Defaults to "root".
            adom (str): Name of the ADOM. Defaults to the ADOM set in the API instance.
    
        Returns:
            bool: True if the FortiAP is online, False otherwise.
        """
    
        params = {
            "url": f"/pm/config/adom/{adom or self.api.adom}/obj/wireless-controller/wtp",
            "scope member": [
                {
                    "name": fortigate,
                    "vdom": vdom
                }
            ],
        }
    
        response = self.post(method="get", params=params)
    
        for ap in response["data"]:
            if ap["wtp-id"] == wtp_id:
                return ap["_conn-state"] == 2
        return False
