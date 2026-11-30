import unittest
from unittest.mock import Mock, patch

import scrapper


class FetchWebsiteTests(unittest.TestCase):
    def test_invalid_urls_are_rejected_before_requesting(self):
        for invalid_url in ("", "example.com", "ftp://example.com", "https://"):
            with self.subTest(url=invalid_url):
                with patch("scrapper.requests.get") as get:
                    with self.assertRaises(ValueError):
                        scrapper.fetch_website_contents(invalid_url)

                    get.assert_not_called()

    @patch("scrapper.requests.get")
    def test_content_request_has_a_timeout(self, get):
        get.return_value = Mock(content=b"<html><body>Example</body></html>")

        scrapper.fetch_website_contents("https://example.com")

        self.assertEqual(get.call_args.kwargs["timeout"], scrapper.REQUEST_TIMEOUT)
        get.return_value.raise_for_status.assert_called_once_with()

    @patch("scrapper.requests.get")
    def test_link_request_has_a_timeout(self, get):
        get.return_value = Mock(content=b"<html><a href='/about'>About</a></html>")

        scrapper.fetch_website_links("https://example.com")

        self.assertEqual(get.call_args.kwargs["timeout"], scrapper.REQUEST_TIMEOUT)
        get.return_value.raise_for_status.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
