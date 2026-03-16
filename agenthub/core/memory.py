"""
Simple key-value memory system.

Stores facts that the agent discovers during a run so it can refer back to
them in subsequent reasoning steps.
"""

from __future__ import annotations

import json
import os
from pathlib import Path


class Memory:
    """In-process memory store with optional disk persistence."""

    def __init__(self, persist_path: str | None = None) -> None:
        self._entries: list[dict[str, str]] = []
        self._persist_path = persist_path
        if persist_path and os.path.exists(persist_path):
            self._load()

    def __repr__(self) -> str:
        return f"<Memory entries={len(self._entries)} persist={self._persist_path!r}>"

    def __len__(self) -> int:
        return len(self._entries)

    # ── public API ──────────────────────────────────────────────

    def store(self, key: str, value: str) -> None:
        """Add a memory entry."""
        self._entries.append({"key": key, "value": value})
        if self._persist_path:
            self._save()

    def recall(self, query: str, top_k: int = 5) -> list[dict[str, str]]:
        """Retrieve entries whose key contains *query* (simple substring match)."""
        query_lower = query.lower()
        matches = [e for e in self._entries if query_lower in e["key"].lower()]
        return matches[-top_k:]

    def recall_all(self) -> str:
        """Return all memories formatted as a string context block."""
        if not self._entries:
            return ""
        lines = [f"- {e['key']}: {e['value']}" for e in self._entries[-20:]]
        return "\n".join(lines)

    def clear(self) -> None:
        self._entries.clear()
        if self._persist_path:
            self._save()

    # ── persistence ─────────────────────────────────────────────

    def _save(self) -> None:
        path = Path(self._persist_path)  # type: ignore[arg-type]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self._entries, ensure_ascii=False, indent=2), encoding="utf-8")

    def _load(self) -> None:
        path = Path(self._persist_path)  # type: ignore[arg-type]
        try:
            self._entries = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, FileNotFoundError):
            self._entries = []
