# Python File Explorer (Tkinter)

A clean, cross-platform file manager written in Python using Tkinter — supports browsing, search, open with default app, create folder, rename, copy, move (cut/paste), delete, context menu, breadcrumbs, and a status bar.

## Features
- 🗂️ Tree view with **Name / Type / Size / Modified**
- 🔎 **Search** by name (quick filter)
- 📁 **Open** files/folders (uses default OS app)
- ➕ **New Folder**, ✏️ **Rename**, 🗑️ **Delete**
- 📋 **Copy/Cut/Paste** (files & folders)
- ⌨️ Keyboard shortcuts (Ctrl+O, Ctrl+Shift+N, F2, Del, etc.)
- 🌐 Cross-platform: Windows / macOS / Linux (uses `open`/`xdg-open`)

## Quick Start
```bash
python -m venv .venv
. .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
python -m file_explorer
# or
file-explorer
