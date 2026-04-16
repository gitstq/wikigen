"""
wikigen database layer
Stores knowledge fragments as a local JSON file.
Schema: { "fragments": [ FragmentDict, ... ] }
"""

import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional


FragmentDict = Dict[str, Any]


class WikiDB:
    """Simple JSON-backed knowledge fragment database."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._data: Dict[str, Any] = {"version": 1, "fragments": []}
        self._load()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """Load database from disk."""
        if self.db_path.exists():
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
                if "fragments" not in self._data:
                    self._data["fragments"] = []
            except (json.JSONDecodeError, IOError):
                self._data = {"version": 1, "fragments": []}

    def _save(self) -> None:
        """Persist database to disk."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def add(self, fragment: FragmentDict) -> str:
        """Add a new fragment. Returns the assigned id."""
        frag_id = fragment.get("id") or str(uuid.uuid4())[:8]
        fragment["id"] = frag_id
        if "created_at" not in fragment:
            fragment["created_at"] = int(time.time())
        self._data["fragments"].append(fragment)
        self._save()
        return frag_id

    def get(self, frag_id: str) -> Optional[FragmentDict]:
        """Get a fragment by id."""
        for frag in self._data["fragments"]:
            if frag.get("id") == frag_id:
                return frag
        return None

    def update(self, frag_id: str, updates: Dict[str, Any]) -> bool:
        """Update a fragment by id. Returns True if found."""
        for frag in self._data["fragments"]:
            if frag.get("id") == frag_id:
                frag.update(updates)
                frag["updated_at"] = int(time.time())
                self._save()
                return True
        return False

    def delete(self, frag_id: str) -> bool:
        """Delete a fragment by id. Returns True if found."""
        before = len(self._data["fragments"])
        self._data["fragments"] = [
            f for f in self._data["fragments"] if f.get("id") != frag_id
        ]
        if len(self._data["fragments"]) < before:
            self._save()
            return True
        return False

    def all(self) -> List[FragmentDict]:
        """Return all fragments."""
        return list(self._data["fragments"])

    def count(self) -> int:
        """Return fragment count."""
        return len(self._data["fragments"])

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(
        self,
        query: str,
        tags: Optional[List[str]] = None,
        limit: int = 20,
    ) -> List[FragmentDict]:
        """
        Simple keyword + tag search.
        Scores by occurrence in title, summary, content, tags, concepts.
        """
        query_lower = query.lower()
        results: List[Dict[str, Any]] = []

        for frag in self._data["fragments"]:
            score = 0

            # Tag filter (exact match required if specified)
            if tags:
                frag_tags = [t.lower() for t in frag.get("tags", [])]
                if not any(t.lower() in frag_tags for t in tags):
                    continue

            # Keyword scoring
            title = frag.get("title", "").lower()
            summary = frag.get("summary", "").lower()
            content = frag.get("content", "").lower()
            concepts = " ".join(frag.get("concepts", [])).lower()
            frag_tags_str = " ".join(frag.get("tags", [])).lower()

            if query_lower in title:
                score += 10
            if query_lower in summary:
                score += 5
            if query_lower in concepts:
                score += 4
            if query_lower in frag_tags_str:
                score += 3
            if query_lower in content:
                score += 1

            if score > 0 or not query_lower:
                results.append({"fragment": frag, "score": score})

        results.sort(key=lambda x: x["score"], reverse=True)
        return [r["fragment"] for r in results[:limit]]

    def get_all_tags(self) -> List[str]:
        """Return unique tags across all fragments, sorted by frequency."""
        tag_counts: Dict[str, int] = {}
        for frag in self._data["fragments"]:
            for tag in frag.get("tags", []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        return sorted(tag_counts.keys(), key=lambda t: -tag_counts[t])

    def get_all_concepts(self) -> List[str]:
        """Return all unique concepts across fragments."""
        concepts: set = set()
        for frag in self._data["fragments"]:
            for c in frag.get("concepts", []):
                concepts.add(c)
        return sorted(concepts)
