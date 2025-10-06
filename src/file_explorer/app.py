#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================================================
Project: Python File Explorer (Tkinter)
File: app.py
Author: Mobin Yousefi (GitHub: https://github.com/mobinyousefi-cs)
Created: 2025-10-06
Updated: 2025-10-06
License: MIT License (see LICENSE file for details)
=========================================================================================================

Description:
Main application module. Wires Tkinter root, menu bar, key bindings, and the
Explorer UI widget. Provides handlers for core file operations using only
standard libraries (tkinter, os, shutil).

Usage:
python -m file_explorer

Notes:
- Cross-platform (Windows/macOS/Linux). Uses `os.startfile` on Windows and
  subprocess opener fallbacks for POSIX.
"""
from __future__ import annotations

import os
import shutil
import sys
import subprocess
from pathlib import Path
from tkinter import Tk, Menu, filedialog, messagebox

from .ui import ExplorerFrame
from .utils import is_subpath, confirm, platform_open_path


class FileExplorerApp:
    def __init__(self) -> None:
        self.root = Tk()
        self.root.title("Python File Explorer")
        self.root.geometry("1000x640")
        self._make_menu()

        # Start in home directory
        self.start_dir = Path.home()
        self.explorer = ExplorerFrame(self.root, on_open=self.open_item, on_action=self._on_action)
        self.explorer.pack(fill="both", expand=True)
        self.explorer.load_directory(self.start_dir)

        self._bind_keys()

    # ------------------------- UI Setup ------------------------- #
    def _make_menu(self) -> None:
        menubar = Menu(self.root)

        file_menu = Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open...", accelerator="Ctrl+O", command=self._menu_open)
        file_menu.add_command(label="New Folder", accelerator="Ctrl+Shift+N", command=self._menu_new_folder)
        file_menu.add_separator()
        file_menu.add_command(label="Quit", accelerator="Ctrl+Q", command=self.root.quit)
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Copy", accelerator="Ctrl+C", command=self._menu_copy)
        edit_menu.add_command(label="Cut", accelerator="Ctrl+X", command=self._menu_cut)
        edit_menu.add_command(label="Paste", accelerator="Ctrl+V", command=self._menu_paste)
        edit_menu.add_separator()
        edit_menu.add_command(label="Rename", accelerator="F2", command=self._menu_rename)
        edit_menu.add_command(label="Delete", accelerator="Del", command=self._menu_delete)
        menubar.add_cascade(label="Edit", menu=edit_menu)

        help_menu = Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self._menu_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def _bind_keys(self) -> None:
        self.root.bind("<Control-o>", lambda e: self._menu_open())
        self.root.bind("<Control-Shift-N>", lambda e: self._menu_new_folder())
        self.root.bind("<Control-q>", lambda e: self.root.quit())
        self.root.bind("<Control-c>", lambda e: self._menu_copy())
        self.root.bind("<Control-x>", lambda e: self._menu_cut())
        self.root.bind("<Control-v>", lambda e: self._menu_paste())
        self.root.bind("<F2>", lambda e: self._menu_rename())
        self.root.bind("<Delete>", lambda e: self._menu_delete())

    # ------------------------- Menu Commands ------------------------- #
    def _menu_open(self) -> None:
        path = filedialog.askdirectory(initialdir=str(self.explorer.current_dir))
        if path:
            self.explorer.load_directory(Path(path))

    def _menu_new_folder(self) -> None:
        self.explorer.create_folder()

    def _menu_copy(self) -> None:
        self.explorer.set_clipboard(mode="copy")

    def _menu_cut(self) -> None:
        self.explorer.set_clipboard(mode="cut")

    def _menu_paste(self) -> None:
        self.explorer.paste_clipboard()

    def _menu_rename(self) -> None:
        self.explorer.rename_selected()

    def _menu_delete(self) -> None:
        self.explorer.delete_selected()

    def _menu_about(self) -> None:
        messagebox.showinfo(
            "About",
            "Python File Explorer\n\n"
            "• Tkinter GUI\n"
            "• Browse, create, rename, copy, move, delete files/folders\n"
            "• Context menu, breadcrumbs, search, status bar\n\n"
            "Author: Mobin Yousefi (MIT License)",
        )

    # ------------------------- Item Open ------------------------- #
    def _on_action(self, action: str) -> None:
        """Optional hook for status updates or logging."""
        # Placeholder for extension (e.g., logging)
        pass

    def open_item(self, path: Path) -> None:
        try:
            if path.is_dir():
                self.explorer.load_directory(path)
            else:
                platform_open_path(path)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Open Error", f"Could not open:\n{path}\n\n{exc}")


def run() -> None:
    app = FileExplorerApp()
    app.root.mainloop()
