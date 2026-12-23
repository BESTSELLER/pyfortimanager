import unittest

from requests import Request

from pyfortimanager.core.auth import BearerTokenAuth


class BearerTokenAuthTests(unittest.TestCase):
    def test_adds_bearer_token_to_prepared_request(self):
        request = Request("GET", "https://fmg.example/jsonrpc").prepare()

        result = BearerTokenAuth("secret-token")(request)

        self.assertIs(result, request)
        self.assertEqual(request.headers["Authorization"], "Bearer secret-token")

    def test_rejects_empty_or_whitespace_tokens(self):
        for token in ("", " ", "\t"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                BearerTokenAuth(token)


if __name__ == "__main__":
    unittest.main()
