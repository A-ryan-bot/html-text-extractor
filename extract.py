#!/usr/bin/env python3
"""Extract readable text from a web page."""

import argparse
import sys
import urllib.parse

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}

SCRIPT_TAGS = {"script", "style", "nav", "footer", "header", "noscript", "iframe"}


def fetch_html(url: str, timeout: int = 15) -> str:
    """Fetch HTML content from a URL and return the decoded text."""
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()

    content_type = resp.headers.get("Content-Type", "")
    if "charset" not in content_type and resp.apparent_encoding:
        resp.encoding = resp.apparent_encoding

    return resp.text


BLOCK_TAGS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "pre", "figcaption"}


def extract_text(html: str) -> str:
    """Extract clean, readable text from raw HTML."""
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(SCRIPT_TAGS):
        tag.decompose()

    root = soup.find("main") or soup.find("article") or soup.body or soup

    # Get all block elements, but skip ones nested inside another block element
    # so we don't duplicate text.
    blocks = root.find_all(BLOCK_TAGS)
    seen: set = set()
    lines: list[str] = []

    for block in blocks:
        # Skip if this block is inside another block we already visited
        if any(parent in seen for parent in block.parents):
            continue
        seen.add(block)
        text = block.get_text(" ", strip=True)
        if text:
            tag_name = block.name
            if tag_name.startswith("h") and tag_name[1:].isdigit():
                prefix = "#" * int(tag_name[1])
                lines.append(f"{prefix} {text}")
            elif tag_name == "li":
                lines.append(f"- {text}")
            else:
                lines.append(text)

    return "\n\n".join(lines).strip()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="extract",
        description="Extract readable text from a web page.",
    )
    parser.add_argument(
        "url",
        help="The URL to fetch text from (http/https).",
    )
    parser.add_argument(
        "-o", "--output",
        help="Write output to a file instead of stdout.",
    )
    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=15,
        help="Request timeout in seconds (default: 15).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    parsed = urllib.parse.urlparse(args.url)
    if parsed.scheme not in ("http", "https"):
        print(f"error: unsupported scheme '{parsed.scheme}'. Use http or https.", file=sys.stderr)
        return 1

    try:
        html = fetch_html(args.url, timeout=args.timeout)
    except requests.ConnectionError:
        print(f"error: could not connect to '{args.url}'", file=sys.stderr)
        return 1
    except requests.Timeout:
        print(f"error: request timed out after {args.timeout}s", file=sys.stderr)
        return 1
    except requests.HTTPError as exc:
        print(f"error: HTTP {exc.response.status_code} from '{args.url}'", file=sys.stderr)
        return 1
    except requests.RequestException as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    text = extract_text(html)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Saved {len(text)} chars to {args.output}")
    else:
        print(text)

    return 0


if __name__ == "__main__":
    sys.exit(main())