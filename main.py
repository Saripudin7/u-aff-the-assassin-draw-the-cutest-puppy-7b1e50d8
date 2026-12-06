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
import struct
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
MAX_BYTES = 1_048_576
# SHA-256 of the entry.png shipped in this repository. If the image is
# ever re-rendered, update this pin to the new file's digest.
EXPECTED_SHA256 = (
    "ada0a90cb9ffe87b69a3bea3498909c92d369b951c7e21c5098761d045cfd732"
)


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHUNK_HEADER_BYTES = 8  # 4-byte length + 4-byte type
CHUNK_CRC_BYTES = 4
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


class PngValidationError(ValueError):
    """Raised when entry.png fails a structural, digest, or size check."""


@dataclass
class PngChunk:
    """One PNG chunk: its type, file offset, payload length, CRC result."""

    kind: bytes
    offset: int
    length: int
    crc_ok: bool

    @property
    def name(self) -> str:
        return self.kind.decode("latin-1")


@dataclass
class PngReport:
    """Everything the validators learned about one PNG file."""

    width: int
    height: int
    size: int
    digest: str
    chunks: list = field(default_factory=list)

    @property
    def chunk_count(self) -> int:
        return len(self.chunks)

    @property
    def idat_bytes(self) -> int:
        return sum(c.length for c in self.chunks if c.kind == b"IDAT")

    @property
    def chunk_names(self) -> list:
        return [c.name for c in self.chunks]


def _chunk_bounds(data: bytes, offset: int) -> tuple:
    """Return (length, kind, payload_end, chunk_end) for the chunk at offset.

    Raises PngValidationError on a truncated header or payload instead of
    letting struct.unpack or slicing fail with an unrelated error.
    """
    if offset + CHUNK_HEADER_BYTES > len(data):
        raise PngValidationError(
            f"truncated chunk header at offset {offset}")
    length, kind = struct.unpack(">I4s", data[offset:offset + 8])
    payload_end = offset + CHUNK_HEADER_BYTES + length
    chunk_end = payload_end + CHUNK_CRC_BYTES
    if chunk_end > len(data):
        raise PngValidationError(
            f"truncated {kind.decode('latin-1')} chunk at offset {offset}")
    return length, kind, payload_end, chunk_end


def _check_chunk_crc(data: bytes, offset: int, payload_end: int,
                     chunk_end: int) -> bool:
    """Compare the stored CRC-32 against the CRC of type + payload."""
    stored = struct.unpack(">I", data[chunk_end - 4:chunk_end])[0]
    actual = zlib.crc32(data[offset + 4:payload_end]) & 0xFFFFFFFF
    return stored == actual


def iter_png_chunks(data: bytes):
    """Yield a PngChunk per chunk in `data`, CRC-checked as it goes.

    The 8-byte PNG signature must already have been verified by the
    caller; iteration starts right after it and stops at the first chunk
    whose end reaches the end of the file.
    """
    offset = len(PNG_SIGNATURE)
    while offset < len(data):
        length, kind, payload_end, chunk_end = _chunk_bounds(data, offset)
        crc_ok = _check_chunk_crc(data, offset, payload_end, chunk_end)
        if not crc_ok:
            raise PngValidationError(
                f"bad CRC-32 in {kind.decode('latin-1')} chunk "
                f"at offset {offset}")
        yield PngChunk(kind=kind, offset=offset, length=length, crc_ok=crc_ok)
        offset = chunk_end


def _check_signature_and_size(data: bytes, path: Path) -> None:
    if data[:len(PNG_SIGNATURE)] != PNG_SIGNATURE:
        raise PngValidationError(f"{path.name} is not a PNG file")
    if len(data) > MAX_BYTES:
        raise PngValidationError(
            f"{path.name} is {len(data)} bytes, over the 1 MiB gate")


def _check_digest(data: bytes) -> str:
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise PngValidationError(f"entry.png sha256 mismatch: {digest}")
    return digest


def _check_chunk_sequence(chunks: list, data: bytes) -> tuple:
    """Enforce PNG ordering rules and read the IHDR dimensions.

    IHDR must be first, exactly 13 bytes, and carry 1024x1024; at least
    one IDAT must be present; IEND must be the final, zero-length chunk
    with nothing after it.
    """
    if not chunks or chunks[0].kind != b"IHDR":
        raise PngValidationError("first chunk is not IHDR")
    if chunks[0].length != 13:
        raise PngValidationError("bad IHDR chunk length")
    # Critical chunks (IHDR, PLTE, IDAT, IEND) must each appear at most
    # once, except IDAT which may repeat; a duplicated IHDR or IEND is
    # a malformed file, not a second image.
    seen_singletons = set()
    for chunk in chunks:
        if chunk.kind in (b"IHDR", b"PLTE", b"IEND"):
            if chunk.kind in seen_singletons:
                raise PngValidationError(
                    f"duplicate {chunk.name} chunk")
            seen_singletons.add(chunk.kind)
    # A palette, when present, must come before the first IDAT chunk.
    names = [c.kind for c in chunks]
    if b"PLTE" in names and b"IDAT" in names:
        if names.index(b"PLTE") > names.index(b"IDAT"):
            raise PngValidationError("PLTE chunk appears after IDAT")
    first = chunks[0]
    width, height = struct.unpack(
        ">II", data[first.offset + 8:first.offset + 16])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise PngValidationError(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    if not any(c.kind == b"IDAT" for c in chunks):
        raise PngValidationError("missing IDAT chunk (no image data)")
    if chunks[-1].kind != b"IEND" or chunks[-1].length != 0:
        raise PngValidationError("IEND must be the final zero-length chunk")
    if chunks[-1].offset + CHUNK_HEADER_BYTES + CHUNK_CRC_BYTES != len(data):
        raise PngValidationError("trailing bytes after IEND chunk")
    return width, height


def validate_png(path: Path) -> PngReport:
    """Stdlib-only validation of a PNG file, from bytes to full report.

    Checks, in order: PNG signature, 1 MiB size gate, pinned SHA-256,
    CRC-32 of every chunk, IHDR-first ordering with 1024x1024
    dimensions, presence of image data, and a clean IEND terminator.
    """
    data = path.read_bytes()
    _check_signature_and_size(data, path)
    digest = _check_digest(data)
    chunks = list(iter_png_chunks(data))
    width, height = _check_chunk_sequence(chunks, data)
    return PngReport(width=width, height=height, size=len(data),
                     digest=digest, chunks=chunks)


def format_summary(dst: Path, source: PngReport, published: PngReport) -> str:
    """Multi-line run summary: what was published, and what was checked.

    The summary names the chunk inventory (types in file order, with the
    IDAT payload total) so a bad render is visible at a glance, and it
    confirms the published copy's digest matches the pinned source.
    """
    chunk_list = ", ".join(source.chunk_names)
    lines = [
        f"wrote {dst}",
        f"  size: {source.size} bytes ({source.width}x{source.height} PNG)",
        f"  sha256: {source.digest}",
        f"  chunks ({source.chunk_count}): {chunk_list}",
        f"  image data: {source.idat_bytes} bytes in IDAT",
        f"  checks: signature OK, size gate OK, sha256 pin OK, "
        f"all chunk CRCs OK, IEND OK",
        f"  copy verified: published sha256 {published.digest} "
        f"matches source",
    ]
    return "\n".join(lines)


def _atomic_publish(src: Path, dst: Path) -> None:
    """Copy `src` to `dst` atomically, so a crash never leaves a half file.

    The bytes are written to a temporary sibling of the destination in
    the same directory, flushed to disk with fsync, and then moved into
    place with os.replace, which is atomic on one filesystem. The temp
    file is removed again if anything goes wrong mid-write.
    """
    tmp = dst.with_name(dst.name + ".tmp")
    try:
        with open(tmp, "wb") as handle:
            handle.write(src.read_bytes())
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, dst)
    except BaseException:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _verify_copy_matches(source: PngReport, copy: PngReport) -> None:
    """The published file must be byte-identical to the validated source."""
    if copy.digest != source.digest:
        raise PngValidationError(
            f"published copy sha256 mismatch: {copy.digest}")
    if copy.size != source.size:
        raise PngValidationError(
            f"published copy size {copy.size} != source size {source.size}")
    if (copy.width, copy.height) != (source.width, source.height):
        raise PngValidationError("published copy dimensions changed")


def main() -> int:
    source = validate_png(SRC)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    _atomic_publish(SRC, dst)
    # Verify the copy on disk, not just the source: the bytes that were
    # actually published must be the exact pinned image.
    published = validate_png(dst)
    _verify_copy_matches(source, published)
    print(format_summary(dst, source, published))
    return 0


if __name__ == "__main__":
    sys.exit(main())
