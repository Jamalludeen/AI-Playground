import importlib
import sys
import unittest
from unittest.mock import patch


class MainModuleTests(unittest.TestCase):
    @patch("requests.post")
    @patch("requests.get")
    @patch("openai.OpenAI")
    def test_import_does_not_start_requests_or_create_client(
        self, openai_client, get, post
    ):
        sys.modules.pop("main", None)

        importlib.import_module("main")

        openai_client.assert_not_called()
        get.assert_not_called()
        post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
