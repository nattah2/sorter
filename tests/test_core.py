#!/usr/bin/env python3

"""
Tests for sorter.core module.

These tests use tmp_path to ensure filesystem operations never escape
the test sandbox. Tests will fail initially - that's expected and drives
the implementation.
"""

from unittest.mock import patch
from sorter.core import (
    iterateOverDirectory,
    hashFile:w,
    getMimeType,
    move,
    appendHistory,
    FileEntry
)


def test_iterate_over_directory_only_sees_tmp(tmp_path):
    """Safety net: verify directory walking stays in sandbox."""
    (tmp_path / "a.txt").write_text("hello")
    (tmp_path / "b.bin").write_bytes(b"\x00\x01")

    seen = []
    iterateOverDirectory(tmp_path, lambda p: seen.append(p))

    assert all(str(tmp_path) in p for p in seen)
    assert len(seen) == 2


def test_hash_file_is_stable(tmp_path):
    """Hash function should return consistent results."""
    p = tmp_path / "file.txt"
    p.write_text("abc")

    h1 = hashFile:w(p)
    h2 = hashFile:w(p)

    assert h1 == h2


def test_mime_type_text_file(tmp_path):
    """MIME type detection should work for basic text files."""
    p = tmp_path / "note.txt"
    p.write_text("hello")

    assert getMimeType(p) == "text/plain"


def test_move_does_not_touch_real_fs():
    """Move should not touch real filesystem during testing (mocked)."""
    with patch("sorter.core.shutil.move") as mock_move:
        move("a.txt", "b.txt")
        mock_move.assert_called_once_with("a.txt", "b.txt")


def test_move_within_tmp(tmp_path):
    """Move should work correctly within temporary directory."""
    src = tmp_path / "src.txt"
    dst = tmp_path / "dst.txt"
    src.write_text("data")

    move(src, dst)

    assert not src.exists()
    assert dst.exists()


def test_append_history_creates_entry(tmp_path):
    """appendHistory should create and return a history entry.
    
    This test defines intent - it will fail until appendHistory is
    refactored to return the entry instead of silently appending.
    """
    f = tmp_path / "x.txt"
    f.write_text("hi")

    fe = FileEntry.from_path(f)
    entry = appendHistory(fe, tmp_path / "out.txt")

    assert entry.action == "move"
    assert entry.source == fe.path
