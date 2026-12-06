#!/usr/bin/env python3
"""Entrypoint: draw the front page with render.py, or fall back to entry.jpg.

Writes /output/entry.png (JPEG bytes are allowed; the name stays entry.png).
No network. Deterministic.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

OUT = "/output/entry.png"


def main():
    os.makedirs("/output", exist_ok=True)
    try:
        import render
        render.build(OUT)
    except Exception:
        src = os.path.join(HERE, "entry.jpg")
        shutil.copyfile(src, OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
