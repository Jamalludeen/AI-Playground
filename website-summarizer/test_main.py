import importlib
import io
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, patch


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

    @patch("main.OpenAI")
    @patch("main.load_dotenv")
    @patch("main.os.getenv", return_value=None)
    def test_missing_api_key_fails_before_client_creation(
        self, getenv, load_dotenv, openai_client
    ):
        main = importlib.import_module("main")

        with self.assertRaisesRegex(RuntimeError, "GOOGLE_API_KEY is required"):
            main.create_client()

        load_dotenv.assert_called_once_with()
        openai_client.assert_not_called()

    @patch("main.fetch_website_contents", return_value="Page content")
    def test_summarize_website_passes_page_content_to_model(self, fetch_content):
        main = importlib.import_module("main")
        client = Mock()
        client.chat.completions.create.return_value.choices = [
            Mock(message=Mock(content="Summary"))
        ]

        result = main.summarize_website("https://example.com", client)

        self.assertEqual(result, "Summary")
        fetch_content.assert_called_once_with("https://example.com")
        request = client.chat.completions.create.call_args.kwargs
        self.assertEqual(request["model"], main.GEMINI_MODEL)
        self.assertIn("Page content", request["messages"][1]["content"])

    @patch("main.summarize_website", return_value="Summary")
    @patch("main.create_client", return_value=Mock())
    @patch("main.load_dotenv")
    def test_cli_accepts_url_and_model_overrides(
        self, load_dotenv, create_client, summarize
    ):
        main = importlib.import_module("main")
        output = io.StringIO()

        with redirect_stdout(output):
            main.main(["https://example.com", "--model", "custom-model"])

        load_dotenv.assert_called_once_with()
        summarize.assert_called_once_with(
            "https://example.com", create_client.return_value, model="custom-model"
        )
        self.assertIn("Summary", output.getvalue())


if __name__ == "__main__":
    unittest.main()
