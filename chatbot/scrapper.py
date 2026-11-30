from urllib.parse import urlsplit
from urllib.parse import urljoin

from bs4 import BeautifulSoup
import requests


# Standard headers to fetch a website
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}
REQUEST_TIMEOUT = 10
MAX_CONTENT_LENGTH = 2_000


def _validate_url(url):
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty HTTP(S) URL")

    parsed_url = urlsplit(url.strip())
    if parsed_url.scheme.lower() not in {"http", "https"} or not parsed_url.netloc:
        raise ValueError("url must be an absolute HTTP(S) URL")


def _fetch_soup(url):
    _validate_url(url)
    response = requests.get(url.strip(), headers=headers, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response, BeautifulSoup(response.content, "html.parser")


def fetch_website_contents(url):
    """
    Return the title and contents of the website at the given url;
    truncate to MAX_CONTENT_LENGTH characters as a sensible limit
    """
    _, soup = _fetch_soup(url)
    title = soup.title.get_text(" ", strip=True) if soup.title else "No title found"
    if soup.body:
        for irrelevant in soup.body(["script", "style", "img", "input", "noscript", "svg"]):
            irrelevant.decompose()
        text = soup.body.get_text(separator="\n", strip=True)
    else:
        text = ""
    return (title + "\n\n" + text)[:MAX_CONTENT_LENGTH]


def fetch_website_links(url):
    """
    Return the links on the website at the given URL as absolute URLs.
    """
    response, soup = _fetch_soup(url)
    base_url = response.url or url.strip()
    return [
        urljoin(base_url, link["href"].strip())
        for link in soup.find_all("a", href=True)
        if link["href"].strip()
    ]

