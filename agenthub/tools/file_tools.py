"""
File tools – read and write local files.
"""

from __future__ import annotations

import os
from pathlib import Path

from agenthub.core.tools import Tool

# Restrict file operations to the current working directory tree
_ALLOWED_ROOT = os.getcwd()


def _safe_path(filepath: str) -> Path:
    """Resolve *filepath* and ensure it lives under the allowed root."""
    resolved = Path(filepath).resolve()
    allowed = Path(_ALLOWED_ROOT).resolve()
    if not resolved.is_relative_to(allowed):
        raise PermissionError(f"Access denied: path outside working directory – {resolved}")
    return resolved


def read_file(filepath: str) -> str:
    """Read and return the contents of a text file."""
    path = _safe_path(filepath)
    return path.read_text(encoding="utf-8")


def write_file(filepath: str, content: str) -> str:
    """Write *content* to a file, creating directories as needed."""
    path = _safe_path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"Written {len(content)} chars to {path}"


read_file_tool = Tool(
    name="read_file",
    description="Read the contents of a local text file.",
    parameters={
        "type": "object",
        "properties": {
            "filepath": {"type": "string", "description": "Path to the file."},
        },
        "required": ["filepath"],
    },
    fn=read_file,
)

write_file_tool = Tool(
    name="write_file",
    description="Write content to a local text file.",
    parameters={
        "type": "object",
        "properties": {
            "filepath": {"type": "string", "description": "Path to the file."},
            "content": {"type": "string", "description": "Content to write."},
        },
        "required": ["filepath", "content"],
    },
    fn=write_file,
)
