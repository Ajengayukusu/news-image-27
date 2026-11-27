#!/usr/bin/env python3
"""Entry program for make.fun's news-image-20261127 bounty.

The entry image (assets/entry.png, drawn by draw.py) sums up the world
news of Friday 27 November 2026. This program runs in the grading
sandbox with the standard library only and no network, so it simply
copies the shipped image to the output directory as entry.png.
"""

import os
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    src = here / "assets" / "entry.png"
    data = src.read_bytes()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    dest.write_bytes(data)
    # The grader runs this program twice and both runs must write the
    # same bytes; fail loudly rather than ship a torn copy.
    if dest.read_bytes() != data:
        raise SystemExit("entry.png copy does not match the shipped image")


if __name__ == "__main__":
    main()
