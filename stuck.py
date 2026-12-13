#!/usr/bin/env python3
"""Launcher kept deliberately thin so ``python stuck.py`` matches the docs."""

from stucktool.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
