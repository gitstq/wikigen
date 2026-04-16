"""
wikigen CLI entry point
All commands: add, search, list, build, export, config, stats, delete
"""

import argparse
import json
import sys
import textwrap
from pathlib import Path
from typing import Optional

from wikigen import __version__
from wikigen.config import load_config, save_config, get_db_path, get_wiki_dir, show_config
from wikigen.db import WikiDB
from wikigen.extractor import extract, truncate_text
from wikigen.builder import build
from wikigen.exporter import export_json, export_markdown, export_html


# ------------------------------------------------------------------
# ANSI colors (disable on non-TTY)
# ------------------------------------------------------------------

def _color(code: str, text: str) -> str:
    if sys.stdout.isatty():
        return f"\033[{code}m{text}\033[0m"
    return text

def green(t: str) -> str: return _color("32", t)
def yellow(t: str) -> str: return _color("33", t)
def cyan(t: str) -> str: return _color("36", t)
def bold(t: str) -> str: return _color("1", t)
def red(t: str) -> str: return _color("31", t)
def dim(t: str) -> str: return _color("2", t)


# ------------------------------------------------------------------
# Shared helpers
# ------------------------------------------------------------------

def _print_fragment(frag: dict, verbose: bool = False) -> None:
    """Pretty-print a single fragment."""
    frag_id = frag.get("id", "?")
    title = frag.get("title", "Untitled")
    tags = ", ".join(f"#{t}" for t in frag.get("tags", []))
    summary = frag.get("summary", "")[:120]
    source = frag.get("source", "")

    print(f"  {bold(cyan(frag_id))}  {bold(title)}")
    if tags:
        print(f"         {dim(tags)}")
    if summary:
        wrapped = textwrap.fill(summary, width=72, initial_indent="         ", subsequent_indent="         ")
        print(wrapped)
    if verbose:
        if frag.get("key_points"):
            for point in frag["key_points"]:
                print(f"         • {point}")
        if frag.get("concepts"):
            print(f"         concepts: {', '.join(frag['concepts'][:5])}")
        if source:
            print(f"         source: {dim(source[:80])}")
    print()


# ------------------------------------------------------------------
# Command handlers
# ------------------------------------------------------------------

def cmd_add(args: argparse.Namespace, config: dict) -> int:
    """Add a new knowledge fragment from URL, file, or stdin."""
    try:
        from wikigen.parser import parse
        from wikigen.providers import get_provider
    except ImportError as e:
        print(red(f"Import error: {e}"))
        return 1

    source: Optional[str] = args.source if hasattr(args, "source") else None

    # Extract content
    print(cyan(f"⏳ Extracting content{'from ' + source if source else ' from stdin'}..."))
    try:
        raw_text = extract(source)
    except Exception as e:
        print(red(f"✗ Extraction failed: {e}"))
        return 1

    if not raw_text.strip():
        print(yellow("⚠ No content found. Nothing added."))
        return 1

    raw_text = truncate_text(raw_text, max_chars=6000)
    print(green(f"✓ Extracted {len(raw_text):,} characters"))

    # Get LLM provider
    try:
        llm = get_provider(config)
    except ValueError as e:
        print(red(f"✗ LLM provider error: {e}"))
        return 1

    # Parse with LLM
    language = getattr(args, "language", None) or config.get("language", "zh")
    print(cyan(f"⏳ Parsing with {llm.name()} ({config.get('model', 'default')})..."))
    try:
        fragment = parse(raw_text, llm, language=language, source=source)
    except Exception as e:
        print(red(f"✗ Parsing failed: {e}"))
        return 1

    # Save to DB
    db_path = get_db_path(config)
    db = WikiDB(db_path)
    frag_id = db.add(fragment)

    print(green(f"\n✅ Knowledge fragment saved! ID: {bold(frag_id)}"))
    print()
    _print_fragment(fragment, verbose=True)
    print(dim(f"  Database: {db_path}"))
    return 0


def cmd_search(args: argparse.Namespace, config: dict) -> int:
    """Search knowledge fragments."""
    db_path = get_db_path(config)
    db = WikiDB(db_path)

    query = " ".join(args.query) if args.query else ""
    tags = args.tags.split(",") if getattr(args, "tags", None) else None
    limit = getattr(args, "limit", 20)

    results = db.search(query, tags=tags, limit=limit)

    if not results:
        print(yellow("No results found."))
        if db.count() == 0:
            print(dim("  Your knowledge base is empty. Run `wikigen add <url>` to get started."))
        return 0

    print(bold(f"\n📋 {len(results)} result(s) for '{query}'\n"))
    for frag in results:
        _print_fragment(frag, verbose=getattr(args, "verbose", False))
    return 0


def cmd_list(args: argparse.Namespace, config: dict) -> int:
    """List all knowledge fragments."""
    db_path = get_db_path(config)
    db = WikiDB(db_path)
    fragments = db.all()

    if not fragments:
        print(yellow("Knowledge base is empty."))
        print(dim("  Run `wikigen add <url>` to add your first knowledge fragment."))
        return 0

    # Sort by created_at descending
    fragments.sort(key=lambda f: f.get("created_at", 0), reverse=True)
    limit = getattr(args, "limit", 50)
    shown = fragments[:limit]

    print(bold(f"\n📚 {db.count()} knowledge fragment(s)\n"))
    for frag in shown:
        _print_fragment(frag, verbose=getattr(args, "verbose", False))

    if len(fragments) > limit:
        print(dim(f"  ... and {len(fragments) - limit} more. Use --limit to see all."))
    return 0


def cmd_build(args: argparse.Namespace, config: dict) -> int:
    """Build Markdown wiki from knowledge base."""
    db_path = get_db_path(config)
    db = WikiDB(db_path)

    if db.count() == 0:
        print(yellow("Knowledge base is empty. Nothing to build."))
        return 0

    output_dir = get_wiki_dir(config, getattr(args, "output", None))
    auto_link = not getattr(args, "no_links", False)
    verbose = getattr(args, "verbose", False)

    print(cyan(f"⏳ Building wiki ({db.count()} fragments) → {output_dir}..."))
    try:
        stats = build(db, output_dir, auto_link=auto_link, verbose=verbose)
    except Exception as e:
        print(red(f"✗ Build failed: {e}"))
        return 1

    print(green(f"\n✅ Wiki built successfully!"))
    print(f"   📁 Output:    {bold(str(output_dir))}")
    print(f"   📄 Fragments: {stats['fragments']}")
    print(f"   📝 Files:     {stats['files']}")
    print(f"   🏷️  Tags:      {stats['tags']}")
    print(f"\n   Open: {output_dir}/INDEX.md")
    return 0


def cmd_export(args: argparse.Namespace, config: dict) -> int:
    """Export knowledge base to a file."""
    db_path = get_db_path(config)
    db = WikiDB(db_path)

    if db.count() == 0:
        print(yellow("Knowledge base is empty. Nothing to export."))
        return 0

    fmt = getattr(args, "format", "markdown").lower()
    output_file = getattr(args, "output", None)
    output_path = Path(output_file) if output_file else None

    print(cyan(f"⏳ Exporting {db.count()} fragments as {fmt.upper()}..."))
    try:
        if fmt == "json":
            content = export_json(db, output_path)
        elif fmt == "html":
            content = export_html(db, output_path)
        else:
            content = export_markdown(db, output_path)
    except Exception as e:
        print(red(f"✗ Export failed: {e}"))
        return 1

    if output_path:
        print(green(f"✅ Exported to {bold(str(output_path))}"))
    else:
        print(content)
    return 0


def cmd_delete(args: argparse.Namespace, config: dict) -> int:
    """Delete a knowledge fragment by ID."""
    db_path = get_db_path(config)
    db = WikiDB(db_path)
    frag_id = args.id

    frag = db.get(frag_id)
    if not frag:
        print(red(f"✗ Fragment '{frag_id}' not found."))
        return 1

    print(f"About to delete: {bold(frag.get('title', 'Untitled'))} ({frag_id})")
    if not getattr(args, "yes", False):
        confirm = input("Confirm? [y/N] ").strip().lower()
        if confirm not in ("y", "yes"):
            print("Aborted.")
            return 0

    db.delete(frag_id)
    print(green(f"✅ Deleted fragment {frag_id}"))
    return 0


def cmd_stats(args: argparse.Namespace, config: dict) -> int:
    """Show knowledge base statistics."""
    db_path = get_db_path(config)
    db = WikiDB(db_path)

    fragments = db.all()
    total = len(fragments)

    print(bold(f"\n📊 WikiGen Statistics\n"))
    print(f"  Total fragments:  {bold(str(total))}")
    print(f"  Database path:    {dim(str(db_path))}")

    if total == 0:
        print(dim("\n  Run `wikigen add <url>` to get started."))
        return 0

    # Tags
    all_tags = db.get_all_tags()
    print(f"  Unique tags:      {len(all_tags)}")

    # Source types
    type_counts: dict = {}
    for f in fragments:
        t = f.get("source_type", "note")
        type_counts[t] = type_counts.get(t, 0) + 1

    print(f"\n  {bold('By source type:')}")
    for t, count in sorted(type_counts.items(), key=lambda x: -x[1]):
        bar = "█" * count + "░" * max(0, 10 - count)
        print(f"    {t:<12} {count:3}  {dim(bar[:10])}")

    if all_tags:
        print(f"\n  {bold('Top tags:')}")
        for tag in all_tags[:10]:
            tagged = sum(1 for f in fragments if tag in f.get("tags", []))
            print(f"    #{tag:<20} {tagged}")

    print()
    return 0


def cmd_config(args: argparse.Namespace, config: dict) -> int:
    """Show or modify configuration."""
    sets = getattr(args, "set_values", [])
    if sets:
        for item in sets:
            if "=" not in item:
                print(red(f"✗ Invalid format: '{item}'. Use key=value"))
                return 1
            key, _, value = item.partition("=")
            key = key.strip()
            # Type coercion
            if value.lower() in ("true", "false"):
                value = value.lower() == "true"
            elif value.isdigit():
                value = int(value)
            config[key] = value
        save_config(config)
        print(green("✅ Configuration saved."))

    show = getattr(args, "show", False)
    if show or not sets:
        print(bold("\n⚙️  Current Configuration\n"))
        show_config(config)
    return 0


# ------------------------------------------------------------------
# CLI argument parser
# ------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wikigen",
        description=f"wikigen v{__version__} — CLI LLM Knowledge Extraction & Wiki Builder",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            examples:
              wikigen add https://example.com/article
              wikigen add README.md
              echo "some text" | wikigen add
              wikigen search "machine learning"
              wikigen build --output ./my-wiki
              wikigen export --format html -o export.html
              wikigen config --set provider=anthropic
              wikigen config --set model=claude-3-haiku-20240307
              wikigen config --set api_key=YOUR_KEY
        """),
    )
    parser.add_argument("--version", action="version", version=f"wikigen {__version__}")
    parser.add_argument(
        "--db", metavar="PATH", help="Override database path"
    )

    sub = parser.add_subparsers(dest="command", metavar="COMMAND")

    # add
    p_add = sub.add_parser("add", help="Add a knowledge fragment from URL, file, or stdin")
    p_add.add_argument("source", nargs="?", help="URL or file path (omit to read from stdin)")
    p_add.add_argument("--language", "-l", choices=["zh", "en"], help="Output language (default: from config)")

    # search
    p_search = sub.add_parser("search", help="Search knowledge fragments")
    p_search.add_argument("query", nargs="*", help="Search keywords")
    p_search.add_argument("--tags", "-t", help="Filter by tags (comma-separated)")
    p_search.add_argument("--limit", "-n", type=int, default=20, help="Max results (default: 20)")
    p_search.add_argument("--verbose", "-v", action="store_true", help="Show full details")

    # list
    p_list = sub.add_parser("list", help="List all knowledge fragments")
    p_list.add_argument("--limit", "-n", type=int, default=50, help="Max items (default: 50)")
    p_list.add_argument("--verbose", "-v", action="store_true", help="Show full details")

    # build
    p_build = sub.add_parser("build", help="Build Markdown wiki")
    p_build.add_argument("--output", "-o", metavar="DIR", help="Output directory (default: ./wiki)")
    p_build.add_argument("--no-links", action="store_true", help="Disable [[internal links]]")
    p_build.add_argument("--verbose", "-v", action="store_true", help="Print each file")

    # export
    p_export = sub.add_parser("export", help="Export knowledge base")
    p_export.add_argument("--format", "-f", choices=["markdown", "json", "html"], default="markdown")
    p_export.add_argument("--output", "-o", metavar="FILE", help="Output file (default: stdout)")

    # delete
    p_delete = sub.add_parser("delete", help="Delete a fragment by ID")
    p_delete.add_argument("id", help="Fragment ID")
    p_delete.add_argument("--yes", "-y", action="store_true", help="Skip confirmation")

    # stats
    sub.add_parser("stats", help="Show knowledge base statistics")

    # config
    p_config = sub.add_parser("config", help="Show or modify configuration")
    p_config.add_argument("--set", dest="set_values", metavar="KEY=VALUE", nargs="+",
                          help="Set config values, e.g. --set provider=openai model=gpt-4o-mini")
    p_config.add_argument("--show", action="store_true", help="Show current config")

    return parser


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config = load_config()

    # Override db path if specified
    if getattr(args, "db", None):
        config["db_path"] = args.db

    command = getattr(args, "command", None)

    if command is None:
        parser.print_help()
        sys.exit(0)

    handlers = {
        "add": cmd_add,
        "search": cmd_search,
        "list": cmd_list,
        "build": cmd_build,
        "export": cmd_export,
        "delete": cmd_delete,
        "stats": cmd_stats,
        "config": cmd_config,
    }

    handler = handlers.get(command)
    if handler is None:
        print(red(f"Unknown command: {command}"))
        parser.print_help()
        sys.exit(1)

    try:
        exit_code = handler(args, config)
        sys.exit(exit_code or 0)
    except KeyboardInterrupt:
        print(f"\n{yellow('Interrupted.')}")
        sys.exit(130)
    except Exception as e:
        print(red(f"\n✗ Unexpected error: {e}"))
        if "--debug" in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
