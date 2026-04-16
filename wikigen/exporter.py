"""
wikigen exporter
Export wiki fragments to various formats.
"""

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from wikigen.db import WikiDB, FragmentDict


def export_json(db: WikiDB, output_path: Optional[Path] = None) -> str:
    """Export all fragments to a JSON file (or return as string)."""
    fragments = db.all()
    data = {
        "exported_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "count": len(fragments),
        "fragments": fragments,
    }
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json_str)
    return json_str


def export_markdown(db: WikiDB, output_path: Optional[Path] = None) -> str:
    """Export all fragments as a single Markdown document."""
    fragments = db.all()
    lines = [
        "# WikiGen Knowledge Export\n",
        f"> Exported {time.strftime('%Y-%m-%d %H:%M')} · {len(fragments)} fragments\n",
        "---\n",
    ]

    sorted_frags = sorted(fragments, key=lambda f: f.get("created_at", 0), reverse=True)
    for i, frag in enumerate(sorted_frags, 1):
        title = frag.get("title", "Untitled")
        summary = frag.get("summary", "")
        tags = frag.get("tags", [])
        key_points = frag.get("key_points", [])
        source = frag.get("source", "")
        frag_id = frag.get("id", "")
        created = frag.get("created_at", 0)
        date_str = time.strftime("%Y-%m-%d", time.localtime(created)) if created else ""

        lines.append(f"## {i}. {title}\n")
        if date_str:
            lines.append(f"_`{frag_id}` · {date_str}_\n")
        if tags:
            lines.append(" ".join(f"`#{t}`" for t in tags) + "\n")
        if summary:
            lines.append(f"{summary}\n")
        if key_points:
            for point in key_points:
                lines.append(f"- {point}")
            lines.append("")
        if source:
            if source.startswith("http"):
                lines.append(f"> 🔗 [{source}]({source})\n")
            else:
                lines.append(f"> 📄 `{source}`\n")
        lines.append("---\n")

    content = "\n".join(lines)
    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
    return content


def export_html(db: WikiDB, output_path: Optional[Path] = None) -> str:
    """Export fragments as a self-contained HTML file with basic styling."""
    fragments = db.all()
    sorted_frags = sorted(fragments, key=lambda f: f.get("created_at", 0), reverse=True)

    cards_html = []
    for frag in sorted_frags:
        title = frag.get("title", "Untitled")
        summary = frag.get("summary", "")
        tags = frag.get("tags", [])
        key_points = frag.get("key_points", [])
        source = frag.get("source", "")
        frag_id = frag.get("id", "")
        created = frag.get("created_at", 0)
        date_str = time.strftime("%Y-%m-%d", time.localtime(created)) if created else ""

        tag_html = " ".join(
            f'<span class="tag">#{t}</span>' for t in tags
        )
        points_html = "".join(f"<li>{_esc(p)}</li>" for p in key_points)
        source_html = ""
        if source:
            if source.startswith("http"):
                source_html = f'<div class="source"><a href="{_esc(source)}" target="_blank">🔗 {_esc(source[:80])}</a></div>'
            else:
                source_html = f'<div class="source">📄 <code>{_esc(source)}</code></div>'

        cards_html.append(f"""
    <div class="card" id="{frag_id}">
      <div class="card-header">
        <h2>{_esc(title)}</h2>
        <span class="meta">{frag_id} · {date_str}</span>
      </div>
      <div class="tags">{tag_html}</div>
      <p class="summary">{_esc(summary)}</p>
      {'<ul class="points">' + points_html + '</ul>' if points_html else ''}
      {source_html}
    </div>""")

    html = f"""<!DOCTYPE html>
<html lang="zh">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>WikiGen Knowledge Export</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
           max-width: 900px; margin: 0 auto; padding: 2rem 1rem;
           background: #f8fafc; color: #1e293b; }}
    h1 {{ font-size: 2rem; border-bottom: 3px solid #6366f1; padding-bottom: .5rem; }}
    .meta-bar {{ color: #64748b; margin-bottom: 2rem; font-size: .9rem; }}
    .card {{ background: white; border-radius: 12px; padding: 1.5rem;
             margin-bottom: 1.5rem; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
    .card-header {{ display: flex; justify-content: space-between; align-items: baseline; }}
    .card h2 {{ margin: 0; font-size: 1.2rem; color: #1e40af; }}
    .meta {{ font-size: .75rem; color: #94a3b8; }}
    .tags {{ margin: .5rem 0; }}
    .tag {{ background: #ede9fe; color: #7c3aed; border-radius: 4px;
            padding: 2px 8px; font-size: .8rem; margin-right: 4px; }}
    .summary {{ color: #374151; line-height: 1.7; margin: .5rem 0; }}
    .points {{ color: #374151; line-height: 1.8; }}
    .source {{ font-size: .85rem; color: #6b7280; margin-top: .75rem; }}
    .source a {{ color: #6366f1; text-decoration: none; }}
    .source a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>📚 WikiGen Knowledge Export</h1>
  <div class="meta-bar">
    Exported {time.strftime('%Y-%m-%d %H:%M')} · {len(fragments)} fragments ·
    <a href="https://github.com/gitstq/wikigen">wikigen</a>
  </div>
  {''.join(cards_html)}
</body>
</html>"""

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
    return html


def _esc(text: str) -> str:
    """Basic HTML escaping."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )
