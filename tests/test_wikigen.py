"""
Unit tests for wikigen — core modules
Run: pytest tests/ -v
"""

import json
import tempfile
import time
from pathlib import Path


# ==============================================================
# Test: config
# ==============================================================

def test_load_config_defaults():
    """Config loads with all defaults when no file exists."""
    import importlib, sys

    # Patch HOME to avoid interfering with real ~/.wikigen
    with tempfile.TemporaryDirectory() as tmpdir:
        import os
        orig_home = os.environ.get("HOME", "")
        orig_userprofile = os.environ.get("USERPROFILE", "")
        os.environ["HOME"] = tmpdir
        os.environ["USERPROFILE"] = tmpdir

        # Reload config module to pick up new HOME
        if "wikigen.config" in sys.modules:
            del sys.modules["wikigen.config"]

        from wikigen.config import load_config, DEFAULT_CONFIG
        config = load_config()

        # Restore
        os.environ["HOME"] = orig_home
        os.environ["USERPROFILE"] = orig_userprofile
        if "wikigen.config" in sys.modules:
            del sys.modules["wikigen.config"]

    for key in ("provider", "model", "language", "auto_link"):
        assert key in config, f"Missing key: {key}"


def test_env_override():
    """WIKIGEN_PROVIDER env var overrides default provider."""
    import os, sys

    with tempfile.TemporaryDirectory() as tmpdir:
        orig_home = os.environ.get("HOME", "")
        orig_userprofile = os.environ.get("USERPROFILE", "")
        os.environ["HOME"] = tmpdir
        os.environ["USERPROFILE"] = tmpdir
        os.environ["WIKIGEN_PROVIDER"] = "anthropic"

        if "wikigen.config" in sys.modules:
            del sys.modules["wikigen.config"]

        from wikigen.config import load_config
        config = load_config()
        assert config["provider"] == "anthropic"

        # Restore
        del os.environ["WIKIGEN_PROVIDER"]
        os.environ["HOME"] = orig_home
        os.environ["USERPROFILE"] = orig_userprofile
        if "wikigen.config" in sys.modules:
            del sys.modules["wikigen.config"]


# ==============================================================
# Test: WikiDB
# ==============================================================

def _make_frag(title: str = "Test Fragment", tags=None) -> dict:
    return {
        "title": title,
        "summary": f"Summary for {title}",
        "tags": tags or ["python", "llm"],
        "concepts": ["LLM", "knowledge"],
        "key_points": ["Point A", "Point B"],
        "source_type": "article",
        "language": "en",
        "content": "Some content here.",
        "created_at": int(time.time()),
    }


def test_db_add_get_delete():
    """Basic CRUD operations."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        db_path = Path(f.name)

    try:
        from wikigen.db import WikiDB
        db = WikiDB(db_path)

        frag = _make_frag("CRUD Test")
        frag_id = db.add(frag)
        assert frag_id is not None

        retrieved = db.get(frag_id)
        assert retrieved is not None
        assert retrieved["title"] == "CRUD Test"

        db.delete(frag_id)
        assert db.get(frag_id) is None
        assert db.count() == 0
    finally:
        db_path.unlink(missing_ok=True)


def test_db_search_by_keyword():
    """Keyword search returns relevant fragments."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        db_path = Path(f.name)

    try:
        from wikigen.db import WikiDB
        db = WikiDB(db_path)

        db.add(_make_frag("Python Guide", ["python", "tutorial"]))
        db.add(_make_frag("Rust Intro", ["rust", "systems"]))
        db.add(_make_frag("Python Tips", ["python", "tips"]))

        results = db.search("python")
        titles = [r["title"] for r in results]
        assert "Python Guide" in titles
        assert "Python Tips" in titles
        assert "Rust Intro" not in titles
    finally:
        db_path.unlink(missing_ok=True)


def test_db_search_by_tag():
    """Tag filter returns only matching fragments."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        db_path = Path(f.name)

    try:
        from wikigen.db import WikiDB
        db = WikiDB(db_path)

        db.add(_make_frag("A", ["ml", "python"]))
        db.add(_make_frag("B", ["web", "js"]))

        results = db.search("", tags=["ml"])
        assert len(results) == 1
        assert results[0]["title"] == "A"
    finally:
        db_path.unlink(missing_ok=True)


def test_db_persistence():
    """Data persists between WikiDB instances."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        db_path = Path(f.name)

    try:
        from wikigen.db import WikiDB
        db1 = WikiDB(db_path)
        frag_id = db1.add(_make_frag("Persist Test"))

        # New instance reads same file
        db2 = WikiDB(db_path)
        assert db2.count() == 1
        assert db2.get(frag_id) is not None
    finally:
        db_path.unlink(missing_ok=True)


def test_db_get_all_tags():
    """get_all_tags returns tags sorted by frequency."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        db_path = Path(f.name)

    try:
        from wikigen.db import WikiDB
        db = WikiDB(db_path)

        db.add(_make_frag("A", ["python", "llm"]))
        db.add(_make_frag("B", ["python", "ml"]))
        db.add(_make_frag("C", ["rust"]))

        tags = db.get_all_tags()
        assert tags[0] == "python"  # Most frequent
    finally:
        db_path.unlink(missing_ok=True)


# ==============================================================
# Test: extractor
# ==============================================================

def test_extract_from_file():
    """extract_from_file reads plain text."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        f.write("Hello, wikigen!\nThis is a test.")
        tmp_path = Path(f.name)

    try:
        from wikigen.extractor import extract_from_file
        content = extract_from_file(tmp_path)
        assert "Hello, wikigen!" in content
        assert "This is a test." in content
    finally:
        tmp_path.unlink(missing_ok=True)


def test_extract_missing_file():
    """extract_from_file raises FileNotFoundError for missing files."""
    from wikigen.extractor import extract_from_file
    import pytest
    with pytest.raises(FileNotFoundError):
        extract_from_file(Path("/nonexistent/path/file.txt"))


def test_truncate_text():
    """truncate_text respects max_chars."""
    from wikigen.extractor import truncate_text
    long_text = "A" * 10000
    result = truncate_text(long_text, max_chars=100)
    assert len(result) <= 100


def test_truncate_text_short():
    """truncate_text returns unchanged if short enough."""
    from wikigen.extractor import truncate_text
    short = "Hello world."
    assert truncate_text(short, max_chars=100) == short


def test_strip_html():
    """HTML stripping removes tags and decodes entities."""
    from wikigen.extractor import _strip_html_tags
    html = "<h1>Title</h1><p>Hello &amp; world</p><script>alert(1)</script>"
    result = _strip_html_tags(html)
    assert "<h1>" not in result
    assert "Title" in result
    assert "Hello & world" in result
    assert "alert(1)" not in result


# ==============================================================
# Test: parser (no LLM — stub provider)
# ==============================================================

class _StubLLM:
    """Stub LLM that returns a valid JSON knowledge fragment."""

    def name(self): return "stub"

    def complete(self, messages, **kwargs):
        return json.dumps({
            "title": "Stub Title",
            "summary": "This is a stub summary for testing.",
            "tags": ["test", "stub"],
            "concepts": ["concept1", "concept2"],
            "key_points": ["Point 1", "Point 2"],
            "source_type": "article",
            "language": "en",
        })


def test_parse_returns_fragment():
    """parse() returns a fragment dict with required keys."""
    from wikigen.parser import parse
    frag = parse("Some test text about machine learning.", _StubLLM(), language="en")
    for key in ("title", "summary", "tags", "concepts", "key_points", "content"):
        assert key in frag, f"Missing key: {key}"


def test_parse_with_source():
    """parse() includes source metadata when provided."""
    from wikigen.parser import parse
    frag = parse("Text", _StubLLM(), source="https://example.com")
    assert frag.get("source") == "https://example.com"


def test_parse_content_truncated():
    """parse() stores at most 5000 chars of source content."""
    from wikigen.parser import parse
    big_text = "X" * 10000
    frag = parse(big_text, _StubLLM())
    assert len(frag["content"]) <= 5000


def test_extract_json_with_markdown_block():
    """_extract_json handles markdown-wrapped JSON."""
    from wikigen.parser import _extract_json
    response = '```json\n{"title": "Test", "tags": []}\n```'
    data = _extract_json(response)
    assert data["title"] == "Test"


# ==============================================================
# Test: builder
# ==============================================================

def test_build_creates_files():
    """build() creates INDEX.md and fragment files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from wikigen.db import WikiDB
        from wikigen.builder import build

        db_path = Path(tmpdir) / "test.json"
        out_dir = Path(tmpdir) / "wiki"

        db = WikiDB(db_path)
        db.add(_make_frag("Builder Test", ["test"]))
        db.add(_make_frag("Second Fragment", ["test", "doc"]))

        stats = build(db, out_dir)

        assert (out_dir / "INDEX.md").exists()
        assert stats["fragments"] == 2
        assert stats["files"] >= 3  # 2 fragments + index


def test_build_empty_db():
    """build() returns zero stats for empty database."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from wikigen.db import WikiDB
        from wikigen.builder import build

        db = WikiDB(Path(tmpdir) / "empty.json")
        out_dir = Path(tmpdir) / "wiki"
        stats = build(db, out_dir)
        assert stats["fragments"] == 0


# ==============================================================
# Test: exporter
# ==============================================================

def test_export_json():
    """export_json returns valid JSON with all fragments."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from wikigen.db import WikiDB
        from wikigen.exporter import export_json

        db = WikiDB(Path(tmpdir) / "db.json")
        db.add(_make_frag("Export Test"))

        result = export_json(db)
        data = json.loads(result)
        assert data["count"] == 1
        assert len(data["fragments"]) == 1


def test_export_markdown():
    """export_markdown returns non-empty markdown string."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from wikigen.db import WikiDB
        from wikigen.exporter import export_markdown

        db = WikiDB(Path(tmpdir) / "db.json")
        db.add(_make_frag("MD Export"))

        result = export_markdown(db)
        assert "# WikiGen" in result
        assert "MD Export" in result


def test_export_html():
    """export_html returns valid HTML with fragment data."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from wikigen.db import WikiDB
        from wikigen.exporter import export_html

        db = WikiDB(Path(tmpdir) / "db.json")
        db.add(_make_frag("HTML Export"))

        result = export_html(db)
        assert "<!DOCTYPE html>" in result
        assert "HTML Export" in result


def test_export_to_file():
    """export can write to a file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from wikigen.db import WikiDB
        from wikigen.exporter import export_markdown

        db = WikiDB(Path(tmpdir) / "db.json")
        db.add(_make_frag("File Export"))

        out = Path(tmpdir) / "export.md"
        export_markdown(db, out)
        assert out.exists()
        assert out.stat().st_size > 0


# ==============================================================
# Test: slug and safe filename
# ==============================================================

def test_slug():
    from wikigen.builder import _slug
    assert _slug("Hello World") == "hello-world"
    assert _slug("Python 3.8+") == "python-38"


def test_safe_filename():
    from wikigen.builder import _safe_filename
    result = _safe_filename('File: "Test" <name>')
    assert "/" not in result
    assert "*" not in result
    assert "?" not in result
