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
    def test_content_extraction_uses_title_text_and_omits_non_content_elements(self, get):
        get.return_value = Mock(
            content=(
                b"<html><head><title>  Example site  </title></head>"
                b"<body>Useful text<script>script text</script><style>style text</style>"
                b"<noscript>fallback text</noscript><svg>icon text</svg></body></html>"
            )
        )

        content = scrapper.fetch_website_contents("https://example.com")

        self.assertTrue(content.startswith("Example site\n\n"))
        self.assertIn("Useful text", content)
        self.assertNotIn("script text", content)
        self.assertNotIn("style text", content)
        self.assertNotIn("fallback text", content)
        self.assertNotIn("icon text", content)

    @patch("scrapper.requests.get")
    def test_content_is_limited_to_maximum_length(self, get):
        get.return_value = Mock(content=b"<title>Page</title><body>" + (b"x" * 3_000) + b"</body>")

        content = scrapper.fetch_website_contents("https://example.com")

        self.assertEqual(len(content), scrapper.MAX_CONTENT_LENGTH)

    @patch("scrapper.requests.get")
    def test_content_request_has_a_timeout(self, get):
        get.return_value = Mock(content=b"<html><body>Example</body></html>")

        scrapper.fetch_website_contents("https://example.com")

        self.assertEqual(get.call_args.kwargs["timeout"], scrapper.REQUEST_TIMEOUT)
        get.return_value.raise_for_status.assert_called_once_with()

    @patch("scrapper.requests.get")
    def test_link_request_has_a_timeout(self, get):
        get.return_value = Mock(
            content=b"<html><a href='/about'>About</a></html>",
            url="https://example.com",
        )

        links = scrapper.fetch_website_links("https://example.com")

        self.assertEqual(get.call_args.kwargs["timeout"], scrapper.REQUEST_TIMEOUT)
        get.return_value.raise_for_status.assert_called_once_with()
        self.assertEqual(links, ["https://example.com/about"])

    @patch("scrapper.requests.get")
    def test_links_are_resolved_against_redirected_page_url(self, get):
        get.return_value = Mock(
            content=b"<a href='../about'>About</a><a href=''>Empty</a><a>No URL</a>",
            url="https://example.com/pages/index",
        )

        links = scrapper.fetch_website_links("https://example.com/start")

        self.assertEqual(links, ["https://example.com/about"])


if __name__ == "__main__":
    unittest.main()
