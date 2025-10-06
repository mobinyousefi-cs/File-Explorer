#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================================================
Project: Python File Explorer (Tkinter)
File: test_utils.py
Author: Mobin Yousefi (GitHub: https://github.com/mobinyousefi-cs)
Created: 2025-10-06
Updated: 2025-10-06
License: MIT License (see LICENSE file for details)
=========================================================================================================

Description:
Unit tests for non-GUI utilities in utils.py.
"""
from pathlib import Path
import tempfile

from file_explorer.utils import human_size, safe_copy_or_move, safe_delete


def test_human_size_basic():
    assert human_size(0) == "0 B"
    assert human_size(1023) == "1023 B"
    assert human_size(1024).endswith("KB")


def test_copy_and_delete_file(tmp_path: Path):
    src = tmp_path / "a.txt"
    src.write_text("hello")
    dst_dir = tmp_path / "dst"
    dst_dir.mkdir()
    dst = safe_copy_or_move(src, dst_dir, mode="copy")
    assert dst.exists() and dst.read_text() == "hello"
    safe_delete(dst)
    assert not dst.exists()


def test_move_folder(tmp_path: Path):
    src_dir = tmp_path / "folder"
    src_dir.mkdir()
    (src_dir / "b.txt").write_text("x")
    dst_dir = tmp_path / "dst"
    dst_dir.mkdir()
    dst = safe_copy_or_move(src_dir, dst_dir, mode="cut")
    assert dst.exists() and (dst / "b.txt").exists()
