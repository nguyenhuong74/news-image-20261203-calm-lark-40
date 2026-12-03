#!/usr/bin/env python3
"""Deliver the committed 3 December 2026 news image to the grader.

The front page itself is baked into ``assets/entry.png`` (drawn offline
with Pillow by tools/render.py). This program is deliberately boring:
it locates that file next to itself, copies it byte-for-byte to the
grader's output directory, and then proves the copy is a whole,
in-limits PNG before reporting success.

Standard library only. No network, no clock, no randomness, no image
decoding beyond reading the PNG header fields the gate itself checks.

Output location, in order:
  1. ``MAKEFUN_OUTPUT_DIR`` when set (the grader's /output stand-in),
  2. ``/output`` when that directory already exists,
  3. the ``assets`` directory itself (local smoke test).
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024
ASSET_NAME = "entry.png"


def problems_for(blob):
    """Return a list of gate-relevant defects in ``blob`` (empty = fine)."""
    found = []
    if len(blob) > MAX_BYTES:
        found.append("file is %d bytes, over the %d byte cap"
                     % (len(blob), MAX_BYTES))
    if len(blob) < 33 or blob[:8] != PNG_SIGNATURE:
        found.append("does not start with the PNG signature")
        return found
    if blob[12:16] != b"IHDR":
        found.append("first chunk is not IHDR")
        return found
    width, height = struct.unpack(">II", blob[16:24])
    if width < 1 or height < 1:
        found.append("image is %dx%d" % (width, height))
    if width > MAX_SIDE or height > MAX_SIDE:
        found.append("image is %dx%d, over the %dx%d cap"
                     % (width, height, MAX_SIDE, MAX_SIDE))
    if struct.unpack(">I", blob[29:33])[0] != (
            __import__("zlib").crc32(blob[12:29]) & 0xFFFFFFFF):
        found.append("IHDR chunk checksum does not match")
    return found


def pick_target(source):
    """Resolve where entry.png must land for this run."""
    wanted = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if wanted:
        folder = Path(wanted)
    elif Path("/output").is_dir():
        folder = Path("/output")
    else:
        folder = source.parent
    folder.mkdir(parents=True, exist_ok=True)
    return folder / ASSET_NAME


def run():
    here = Path(__file__).resolve().parent
    source = here / "assets" / ASSET_NAME
    if not source.is_file():
        print("error: committed image missing: %s" % source, file=sys.stderr)
        return 1

    target = pick_target(source)
    try:
        if target.resolve() != source.resolve():
            shutil.copyfile(source, target)
    except OSError as exc:
        print("error: cannot write %s: %s" % (target, exc), file=sys.stderr)
        return 1

    blob = target.read_bytes()
    defects = problems_for(blob)
    if defects:
        for defect in defects:
            print("error: output %s" % defect, file=sys.stderr)
        return 1
    if hashlib.sha256(blob).hexdigest() != hashlib.sha256(
            source.read_bytes()).hexdigest():
        print("error: copied bytes differ from the committed image",
              file=sys.stderr)
        return 1

    width, height = struct.unpack(">II", blob[16:24])
    print("entry.png: %dx%d, %d bytes, sha256 %s"
          % (width, height, len(blob), hashlib.sha256(blob).hexdigest()))
    print("OK: 3 December 2026 front page delivered to %s" % target)
    return 0


if __name__ == "__main__":
    sys.exit(run())
