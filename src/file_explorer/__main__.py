#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================================================
Project: Python File Explorer (Tkinter)
File: __main__.py
Author: Mobin Yousefi (GitHub: https://github.com/mobinyousefi-cs)
Created: 2025-10-06
Updated: 2025-10-06
License: MIT License (see LICENSE file for details)
=========================================================================================================

Description:
Entrypoint for running the File Explorer as a module.
Enables `python -m file_explorer` execution.

Usage:
python -m file_explorer

Notes:
- This defers to app.run() to start the Tkinter mainloop.
"""
from .app import run

if __name__ == "__main__":
    run()
