#!/usr/bin/env python3
"""Draw the Cutest Puppy - entrypoint (stdlib only).

The puppy image is drawn entirely with code (see render.py, which uses
Pillow) and shipped pre-rendered as entry.png next to this file, because
the grading sandbox has no Pillow installed. This entrypoint only copies
that image to the output path, deterministically: same input bytes, same
output bytes, on every run. No network, no extra files.

SPDX-License-Identifier: MIT
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"


def check_png(path: Path) -> None:
    """Stdlib-only sanity check: PNG signature + 1024x1024 IHDR."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    if len(data) > 1_048_576:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")


def main() -> int:
    check_png(SRC)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, out_dir / "entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
