"""Tests for the Memory class."""

from pathlib import Path

from agenthub.core.memory import Memory


class TestMemory:
    def test_store_and_recall(self) -> None:
        mem = Memory()
        mem.store("project:alpha", "launched in Q1")
        mem.store("project:beta", "in development")

        results = mem.recall("alpha")
        assert len(results) == 1
        assert results[0]["value"] == "launched in Q1"

    def test_recall_all(self) -> None:
        mem = Memory()
        mem.store("key1", "val1")
        mem.store("key2", "val2")

        text = mem.recall_all()
        assert "key1" in text
        assert "key2" in text

    def test_recall_all_empty(self) -> None:
        mem = Memory()
        assert mem.recall_all() == ""

    def test_clear(self) -> None:
        mem = Memory()
        mem.store("x", "y")
        mem.clear()
        assert len(mem) == 0

    def test_len(self) -> None:
        mem = Memory()
        assert len(mem) == 0
        mem.store("a", "b")
        assert len(mem) == 1

    def test_repr(self) -> None:
        mem = Memory()
        assert "Memory" in repr(mem)

    def test_persistence(self, tmp_path: Path) -> None:
        path = str(tmp_path / "mem.json")

        # Write
        mem1 = Memory(persist_path=path)
        mem1.store("saved_key", "saved_value")

        # Read back
        mem2 = Memory(persist_path=path)
        results = mem2.recall("saved_key")
        assert len(results) == 1
        assert results[0]["value"] == "saved_value"

    def test_persistence_clear(self, tmp_path: Path) -> None:
        path = str(tmp_path / "mem.json")
        mem = Memory(persist_path=path)
        mem.store("x", "y")
        mem.clear()

        mem2 = Memory(persist_path=path)
        assert len(mem2) == 0
