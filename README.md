# html-text-extractor

Extract readable text from web pages — strips HTML boilerplate and outputs clean text.

## Quick start

```bash
pip install -r requirements.txt
python extract.py https://example.com
```

## Usage

```
extract [-o FILE] [-t SECONDS] URL
```

| Flag | Description |
|------|-------------|
| `-o`, `--output FILE` | Write output to a file instead of stdout |
| `-t`, `--timeout N` | Request timeout in seconds (default: 15) |

### Examples

```bash
# Print text to terminal
python extract.py https://en.wikipedia.org/wiki/Web_scraping

# Save to a file
python extract.py -o article.txt https://example.com/blog/post

# Custom timeout for slow sites
python extract.py -t 30 https://slow-site.com
```

## How it works

1. Fetches the HTML with a browser-like User-Agent header.
2. Strips script, style, nav, footer, header tags.
3. Looks for `<main>` or `<article>` content, falls back to `<body>`.
4. Extracts text from block-level elements (`p`, `li`, headings, etc.), preserving paragraph breaks.

## Requirements

- Python 3.9+
- requests
- beautifulsoup4