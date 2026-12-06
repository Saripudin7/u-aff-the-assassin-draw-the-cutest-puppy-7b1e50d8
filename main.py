#!/usr/bin/env python3
"""Draw the Cutest Puppy - entrypoint (stdlib only).

The puppy image is drawn entirely with code (see render.py, which uses
Pillow) and shipped pre-rendered as entry.png next to this file, because
the grading sandbox has no Pillow installed. This entrypoint only copies
that image to the output path, deterministically: same input bytes, same
output bytes, on every run. No network, no extra files.

Before and after the copy the file is verified three ways: its SHA-256
must match the pinned value recorded below, every PNG chunk's CRC-32
must check out, and the file must end with a proper IEND chunk.

SPDX-License-Identifier: MIT
"""
import hashlib
import os
import shutil
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
MAX_BYTES = 1_048_576
# SHA-256 of the entry.png shipped in this repository. If the image is
# ever re-rendered, update this pin to the new file's digest.
EXPECTED_SHA256 = (
    "ada0a90cb9ffe87b69a3bea3498909c92d369b951c7e21c5098761d045cfd732"
)


def check_png(path: Path) -> tuple:
    """Stdlib-only check: signature, 1024x1024 IHDR, chunk CRCs, IEND."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"entry.png sha256 mismatch: {digest}")
    # Walk every chunk: length + type + data + CRC-32, and require the
    # file to end with a zero-length IEND chunk.
    offset = 8
    seen_ihdr = False
    seen_iend = False
    width = height = None
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError(f"truncated chunk header at offset {offset}")
        length, ctype = struct.unpack(">I4s", data[offset:offset + 8])
        end = offset + 8 + length + 4
        if end > len(data):
            raise ValueError(f"truncated {ctype.decode('latin-1')} chunk")
        stored_crc = struct.unpack(">I", data[end - 4:end])[0]
        actual_crc = zlib.crc32(data[offset + 4:end - 4]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError(f"bad CRC in {ctype.decode('latin-1')} chunk")
        if ctype == b"IHDR":
            if seen_ihdr or length != 13:
                raise ValueError("bad IHDR chunk")
            seen_ihdr = True
            width, height = struct.unpack(">II", data[offset + 8:offset + 16])
        if ctype == b"IEND":
            if length != 0 or end != len(data):
                raise ValueError("IEND must be the final zero-length chunk")
            seen_iend = True
        offset = end
    if not seen_ihdr or not seen_iend:
        raise ValueError("missing IHDR or IEND chunk")
    if (width, height) != (1024, 1024):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    return width, height, len(data), digest


def main() -> int:
    width, height, size, digest = check_png(SRC)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(SRC, dst)
    # Verify the copy, not just the source: the bytes on disk must be
    # the exact pinned image.
    width, height, size, digest = check_png(dst)
    print(f"wrote {dst} ({size} bytes, {width}x{height} PNG, "
          f"sha256 {digest}, gate OK)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
