"""Tests for built-in tools."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from agenthub.tools.file_tools import _safe_path, read_file, write_file


class TestFileTools:
    def test_write_and_read(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("agenthub.tools.file_tools._ALLOWED_ROOT", str(tmp_path))

        filepath = str(tmp_path / "test.txt")
        write_file(filepath, "hello world")
        content = read_file(filepath)
        assert content == "hello world"

    def test_path_traversal_blocked(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("agenthub.tools.file_tools._ALLOWED_ROOT", str(tmp_path))

        with pytest.raises(PermissionError, match="Access denied"):
            _safe_path(str(tmp_path / ".." / ".." / "etc" / "passwd"))

    def test_nested_directory_creation(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("agenthub.tools.file_tools._ALLOWED_ROOT", str(tmp_path))

        filepath = str(tmp_path / "sub" / "dir" / "file.txt")
        result = write_file(filepath, "nested")
        assert "Written" in result
        assert read_file(filepath) == "nested"
