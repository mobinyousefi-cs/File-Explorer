#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================================================
Project: Python File Explorer (Tkinter)
File: ui.py
Author: Mobin Yousefi (GitHub: https://github.com/mobinyousefi-cs)
Created: 2025-10-06
Updated: 2025-10-06
License: MIT License (see LICENSE file for details)
=========================================================================================================

Description:
Tkinter UI layer: ExplorerFrame combines a toolbar (address bar, Back/Up/Home,
search), a Treeview listing with columns (Name, Type, Size, Modified), a
status bar, and right-click context-menu for common operations.

Usage:
from file_explorer.ui import ExplorerFrame

Notes:
- Uses only tkinter/ttk + os/shutil/pathlib.
"""
from __future__ import annotations

import os
import shutil
import time
from dataclasses import dataclass
from pathlib import Path
from tkinter import (
    BOTH,
    BOTTOM,
    END,
    LEFT,
    RIGHT,
    X,
    Y,
    DISABLED,
    NORMAL,
    StringVar,
    Toplevel,
    simpledialog,
    messagebox,
)
from tkinter import ttk

from .utils import human_size, list_dir_entries, safe_rename, safe_delete, safe_copy_or_move


@dataclass
class Clipboard:
    mode: str | None = None  # "copy" | "cut" | None
    paths: list[Path] | None = None


class ExplorerFrame(ttk.Frame):
    def __init__(self, master, on_open, on_action=None):
        super().__init__(master)
        self.on_open = on_open
        self.on_action = on_action or (lambda *_: None)
        self.current_dir = Path.home()
        self.clipboard = Clipboard()

        self._build_toolbar()
        self._build_tree()
        self._build_statusbar()
        self._build_context_menu()

    # ------------------------- Build UI ------------------------- #
    def _build_toolbar(self):
        bar = ttk.Frame(self)
        bar.pack(fill=X)

        self.path_var = StringVar()
        self.search_var = StringVar()

        self.btn_back = ttk.Button(bar, text="◀", width=3, command=self._go_back, state=DISABLED)
        self.btn_up = ttk.Button(bar, text="⬆", width=3, command=self._go_up)
        self.btn_home = ttk.Button(bar, text="🏠", width=3, command=self._go_home)

        self.btn_back.pack(side=LEFT, padx=(4, 2), pady=4)
        self.btn_up.pack(side=LEFT, padx=2, pady=4)
        self.btn_home.pack(side=LEFT, padx=2, pady=4)

        self.entry = ttk.Entry(bar, textvariable=self.path_var)
        self.entry.pack(side=LEFT, fill=X, expand=True, padx=(6, 4), pady=4)
        self.entry.bind("<Return>", lambda e: self._navigate(Path(self.entry.get())))

        self.search_entry = ttk.Entry(bar, width=32, textvariable=self.search_var)
        self.search_entry.pack(side=LEFT, padx=(4, 2), pady=4)
        self.search_entry.bind("<Return>", lambda e: self._apply_search())

        ttk.Button(bar, text="Search", command=self._apply_search).pack(side=LEFT, padx=(2, 4), pady=4)
        ttk.Button(bar, text="New Folder", command=self.create_folder).pack(side=LEFT, padx=(2, 6), pady=4)

    def _build_tree(self):
        columns = ("name", "type", "size", "modified")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", selectmode="extended")
        for col, text, width in [
            ("name", "Name", 420),
            ("type", "Type", 140),
            ("size", "Size", 90),
            ("modified", "Modified", 160),
        ]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)

        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        vsb.pack(side=RIGHT, fill=Y)
        hsb.pack(side=BOTTOM, fill=X)

        self.tree.bind("<Double-1>", self._open_selected)
        self.tree.bind("<Return>", self._open_selected)
        self.tree.bind("<Button-3>", self._popup_context)

    def _build_statusbar(self):
        bar = ttk.Frame(self)
        bar.pack(fill=X, side=BOTTOM)
        self.status_var = StringVar(value="Ready")
        ttk.Label(bar, textvariable=self.status_var, anchor="w").pack(fill=X, padx=6, pady=2)

    def _build_context_menu(self):
        self.menu = ttk.Menu(self, tearoff=0)
        self.menu.add_command(label="Open", command=self._open_selected)
        self.menu.add_separator()
        self.menu.add_command(label="Copy", command=lambda: self.set_clipboard("copy"))
        self.menu.add_command(label="Cut", command=lambda: self.set_clipboard("cut"))
        self.menu.add_command(label="Paste", command=self.paste_clipboard)
        self.menu.add_separator()
        self.menu.add_command(label="Rename", command=self.rename_selected)
        self.menu.add_command(label="Delete", command=self.delete_selected)
        self.menu.add_separator()
        self.menu.add_command(label="New Folder", command=self.create_folder)

    # ------------------------- Public API ------------------------- #
    def load_directory(self, directory: Path):
        directory = Path(directory).expanduser().resolve()
        if not directory.exists() or not directory.is_dir():
            messagebox.showerror("Invalid Path", f"Directory does not exist:\n{directory}")
            return

        # Keep a "back" history (simple, single-step)
        self._prev_dir = getattr(self, "_prev_dir", None)
        if self._prev_dir != directory:
            self.btn_back.config(state=NORMAL if self._prev_dir else DISABLED)

        # Populate list
        self.tree.delete(*self.tree.get_children())
        try:
            entries = list_dir_entries(directory)
        except PermissionError:
            messagebox.showwarning("Permission Denied", f"Cannot access:\n{directory}")
            return

        for e in entries:
            self.tree.insert(
                "", END, iid=str(e.path), values=(e.name, e.type, e.size_hr, e.modified)
            )

        self._prev_dir, self.current_dir = getattr(self, "current_dir", None), directory
        self.path_var.set(str(self.current_dir))
        self._set_status(f"{len(entries)} item(s)")

    def create_folder(self):
        new_name = simpledialog.askstring("New Folder", "Folder name:", parent=self)
        if not new_name:
            return
        target = (self.current_dir / new_name).resolve()
        try:
            target.mkdir(exist_ok=False)
        except FileExistsError:
            messagebox.showerror("Exists", f"'{new_name}' already exists.")
            return
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"Could not create folder:\n{exc}")
            return
        self._refresh()

    def rename_selected(self):
        path = self._get_single_selection()
        if not path:
            return
        new_name = simpledialog.askstring("Rename", "New name:", initialvalue=path.name, parent=self)
        if not new_name or new_name == path.name:
            return
        try:
            safe_rename(path, path.with_name(new_name))
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Rename Error", f"Could not rename:\n{exc}")
            return
        self._refresh()

    def delete_selected(self):
        paths = self._get_multi_selection()
        if not paths:
            return
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Delete {len(paths)} selected item(s)?\n\nThis action cannot be undone.",
            icon=messagebox.WARNING,
        ):
            return
        failed = []
        for p in paths:
            try:
                safe_delete(p)
            except Exception as exc:  # noqa: BLE001
                failed.append((p, str(exc)))
        self._refresh()
        if failed:
            msg = "\n".join(f"• {p}: {err}" for p, err in failed)
            messagebox.showerror("Delete Issues", f"Some items could not be deleted:\n\n{msg}")

    def set_clipboard(self, mode: str):
        paths = self._get_multi_selection()
        if not paths:
            return
        self.clipboard = Clipboard(mode=mode, paths=paths)
        self._set_status(f"{mode.capitalize()} {len(paths)} item(s) to clipboard")

    def paste_clipboard(self):
        if not self.clipboard.paths or not self.clipboard.mode:
            return
        failed = []
        for src in self.clipboard.paths:
            try:
                safe_copy_or_move(src, self.current_dir, mode=self.clipboard.mode)
            except Exception as exc:  # noqa: BLE001
                failed.append((src, str(exc)))
        # If it was a cut (move), clear clipboard
        if self.clipboard.mode == "cut":
            self.clipboard = Clipboard()
        self._refresh()
        if failed:
            msg = "\n".join(f"• {p}: {err}" for p, err in failed)
            messagebox.showerror("Paste Issues", f"Some items could not be pasted:\n\n{msg}")

    # ------------------------- Internals ------------------------- #
    def _navigate(self, path: Path):
        self.load_directory(path)

    def _go_home(self):
        self.load_directory(Path.home())

    def _go_up(self):
        self.load_directory(self.current_dir.parent)

    def _go_back(self):
        if getattr(self, "_prev_dir", None):
            self.load_directory(self._prev_dir)

    def _apply_search(self):
        term = self.search_var.get().strip().lower()
        # Reload base directory then filter rows
        self.load_directory(self.current_dir)
        if not term:
            return
        for iid in self.tree.get_children():
            vals = self.tree.item(iid, "values")
            name = vals[0].lower() if vals else ""
            if term not in name:
                self.tree.detach(iid)
        remaining = len(self.tree.get_children(""))
        self._set_status(f"Search '{term}' → {remaining} item(s)")

    def _popup_context(self, event):
        try:
            # Select row under cursor if not already selected
            row = self.tree.identify_row(event.y)
            if row and row not in self.tree.selection():
                self.tree.selection_set(row)
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def _open_selected(self, _event=None):
        path = self._get_single_selection()
        if not path:
            return
        self.on_open(path)

    def _get_single_selection(self) -> Path | None:
        selection = self.tree.selection()
        if not selection:
            return None
        return Path(selection[0])

    def _get_multi_selection(self) -> list[Path]:
        return [Path(iid) for iid in self.tree.selection()]

    def _refresh(self):
        self.load_directory(self.current_dir)

    def _set_status(self, text: str):
        self.status_var.set(text)
        if callable(self.on_action):
            self.on_action(text)
