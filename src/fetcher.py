"""
HTTP Fetcher for retrieving news article HTML with realistic browser headers.
"""
import os
import httpx
from typing import Tuple

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
}


def fetch_article_html(source: str, timeout: float = 15.0) -> Tuple[str, str]:
    """
    Fetches raw HTML string from a URL or reads from a local file path.

    Args:
        source: URL or local file path.
        timeout: Network timeout in seconds.

    Returns:
        Tuple of (html_text, resolved_url)
    """
    source = source.strip()
    if not source:
        raise ValueError("Article URL or file path cannot be empty.")

    # Check if source is a local HTML file
    if os.path.isfile(source):
        with open(source, "r", encoding="utf-8", errors="replace") as f:
            return f.read(), os.path.abspath(source)

    if not (source.startswith("http://") or source.startswith("https://")):
        if "." in source and not source.startswith("/"):
            source = f"https://{source}"
        else:
            raise ValueError(f"Invalid URL: '{source}'. Must start with http:// or https://")

    with httpx.Client(timeout=timeout, follow_redirects=True, verify=False) as client:
        try:
            response = client.get(source, headers=DEFAULT_HEADERS)
            response.raise_for_status()
            return response.text, str(response.url)
        except httpx.HTTPStatusError as e:
            raise RuntimeError(f"HTTP {e.response.status_code} Error: {e.response.reason_phrase}") from e
        except httpx.ConnectTimeout:
            raise RuntimeError(f"Connection timed out after {timeout}s while fetching {source}")
        except httpx.RequestError as e:
            raise RuntimeError(f"Network error while connecting to {source}: {str(e)}") from e
