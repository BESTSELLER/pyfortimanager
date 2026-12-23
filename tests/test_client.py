import unittest
from unittest.mock import patch

from pyfortimanager import Api


class ApiClientTests(unittest.TestCase):
    @patch("pyfortimanager.core.transport.requests.Session")
    def test_context_manager_closes_owned_session(self, session_factory):
        with Api("https://fmg.example", "token"):
            pass

        session_factory.return_value.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
