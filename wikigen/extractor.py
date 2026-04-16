"""
wikigen extractor
Reads content from URLs, local files, or stdin.
Uses only Python standard library (urllib for HTTP).
"""

import sys
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional
import html
import re


# Supported plain text extensions
TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".rst", ".adoc",
    ".py", ".js", ".ts", ".go", ".rs", ".java",
    ".c", ".cpp", ".h", ".css", ".html", ".htm",
    ".json", ".yaml", ".yml", ".toml", ".ini",
    ".sh", ".bat", ".ps1",
}


def _strip_html_tags(raw_html: str) -> str:
    """Very lightweight HTML → plain text conversion."""
    # Remove script / style blocks
    raw_html = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", raw_html, flags=re.DOTALL | re.IGNORECASE)
    # Replace block-level elements with newlines
    raw_html = re.sub(r"<(br|p|div|h[1-6]|li|tr|blockquote)[^>]*>", "\n", raw_html, flags=re.IGNORECASE)
    # Remove all remaining tags
    raw_html = re.sub(r"<[^>]+>", "", raw_html)
    # Decode HTML entities
    raw_html = html.unescape(raw_html)
    # Collapse whitespace
    lines = [line.strip() for line in raw_html.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)


def extract_from_url(url: str, timeout: int = 15) -> str:
    """
    Fetch text content from a URL.
    Returns plain text (HTML stripped if applicable).
    """
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (compatible; wikigen/1.0; "
                "+https://github.com/gitstq/wikigen)"
            )
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            content_type = resp.headers.get("Content-Type", "")
            raw_bytes = resp.read()
            # Detect encoding
            encoding = "utf-8"
            if "charset=" in content_type:
                encoding = content_type.split("charset=")[-1].strip().split(";")[0]
            try:
                text = raw_bytes.decode(encoding, errors="replace")
            except (LookupError, UnicodeDecodeError):
                text = raw_bytes.decode("utf-8", errors="replace")

            if "html" in content_type.lower():
                text = _strip_html_tags(text)
            return text.strip()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} fetching {url}: {e.reason}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Failed to fetch {url}: {e.reason}") from e


def extract_from_file(path: Path) -> str:
    """
    Read text from a local file.
    Supports plain text and common code formats.
    """
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError(f"Not a file: {path}")

    suffix = path.suffix.lower()
    if suffix not in TEXT_EXTENSIONS:
        # Attempt to read anyway as UTF-8
        pass

    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except IOError as e:
        raise RuntimeError(f"Cannot read file {path}: {e}") from e


def extract_from_stdin() -> str:
    """Read content from stdin."""
    if sys.stdin.isatty():
        return ""
    return sys.stdin.read().strip()


def extract(
    source: Optional[str] = None,
    *,
    timeout: int = 15,
) -> str:
    """
    Universal extractor. Detects source type automatically.

    Args:
        source: URL, file path, or None (reads from stdin)
        timeout: HTTP request timeout in seconds

    Returns:
        Extracted plain text content.
    """
    if source is None:
        return extract_from_stdin()

    if source.startswith("http://") or source.startswith("https://"):
        return extract_from_url(source, timeout=timeout)

    path = Path(source)
    return extract_from_file(path)


def truncate_text(text: str, max_chars: int = 8000) -> str:
    """
    Truncate text to a maximum character count, preserving sentence boundaries.
    """
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    # Try to cut at last sentence boundary
    last_period = max(
        truncated.rfind("."),
        truncated.rfind("。"),
        truncated.rfind("！"),
        truncated.rfind("？"),
    )
    if last_period > max_chars * 0.7:
        return truncated[: last_period + 1]
    return truncated
