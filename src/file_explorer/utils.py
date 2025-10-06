#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================================================
Project: Python File Explorer (Tkinter)
File: utils.py
Author: Mobin Yousefi (GitHub: https://github.com/mobinyousefi-cs)
Created: 2025-10-06
Updated: 2025-10-06
License: MIT License (see LICENSE file for details)
=========================================================================================================

Description:
Utility functions for file operations and formatting (human-readable sizes,
safe copy/move/delete, listing directories, and platform-open helpers).

Usage:
from file_explorer.utils import list_dir_entries, human_size

Notes:
- All functions aim to be side-effect safe and testable (non-GUI).
"""
from __future__ import annotations

import os
import shutil
import sys
import time
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class DirEntry:
    path: Path
    name: str
    type: str  # "File" | "Folder"
    size: int
    size_hr: str
    modified: str


def human_size(nbytes: int) -> str:
    if nbytes is None:
        return "-"
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    size = float(nbytes)
    for unit in units:
        if size < 1024.0 or unit == units[-1]:
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} {unit}"
        size /= 1024.0


def list_dir_entries(directory: Path) -> list[DirEntry]:
    items: list[DirEntry] = []
    with os.scandir(directory) as it:
        for entry in it:
            try:
                is_dir = entry.is_dir(follow_symlinks=False)
                tp = "Folder" if is_dir else "File"
                stat = entry.stat(follow_symlinks=False)
                size = 0 if is_dir else stat.st_size
                items.append(
                    DirEntry(
                        path=Path(entry.path),
                        name=entry.name,
                        type=tp,
                        size=size,
                        size_hr=human_size(size) if not is_dir else "-",
                        modified=time.strftime("%Y-%m-%d %H:%M", time.localtime(stat.st_mtime)),
                    )
                )
            except PermissionError:
                # Skip entries that can't be accessed
                continue
    # Folders first, then files; alpha by name
    items.sort(key=lambda e: (0 if e.type == "Folder" else 1, e.name.lower()))
    return items


def is_subpath(child: Path, parent: Path) -> bool:
    try:
        child = child.resolve()
        parent = parent.resolve()
        return parent in child.parents or child == parent
    except FileNotFoundError:
        return False


def safe_rename(src: Path, dst: Path) -> None:
    src = src.resolve()
    dst = dst.resolve()
    if src == dst:
        return
    if dst.exists():
        raise FileExistsError(f"Target already exists: {dst}")
    src.rename(dst)


def safe_delete(path: Path) -> None:
    path = path.resolve()
    if path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=False)


def safe_copy_or_move(src: Path, dst_dir: Path, mode: str = "copy") -> Path:
    """
    Copy or move src into dst_dir. Returns destination path.
    """
    src = src.resolve()
    dst_dir = dst_dir.resolve()
    if not dst_dir.exists() or not dst_dir.is_dir():
        raise NotADirectoryError(dst_dir)

    dst = dst_dir / src.name
    if dst.exists():
        # Simple collision handling: append counter
        stem, suffix = dst.stem, dst.suffix
        i = 1
        while dst.exists():
            dst = dst_dir / f"{stem} ({i}){suffix}"
            i += 1

    if src.is_dir():
        if mode == "copy":
            shutil.copytree(src, dst)
        else:
            shutil.move(src, dst)
    else:
        if mode == "copy":
            shutil.copy2(src, dst)
        else:
            shutil.move(src, dst)
    return dst


def platform_open_path(path: Path) -> None:
    """
    Open a file/folder with the platform default application.
    """
    path = str(Path(path).resolve())
    if sys.platform.startswith("win"):
        os.startfile(path)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


def confirm(question: str) -> bool:
    # Placeholder (kept for potential headless use or future non-GUI integration)
    return True
