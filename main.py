#!/usr/bin/env python3
"""News Image 4 December 2026 -- "The World Today".

The finished front page already exists as a PNG file bundled next to this
script (image.png). This script does not draw anything and does not touch
the network. Its only job is to carry that finished artwork into the
grading directory: an exact copy lands at $MAKEFUN_OUTPUT_DIR/entry.png.

Before copying, the artwork is checked three ways: it must start with the
PNG magic bytes, it must be a 1024 by 1024 picture, and it must fit inside
one mebibyte. After copying, the written file is read back and compared
byte for byte with the original, so a silent write error cannot slip
through.

Only the Python standard library is used. No third-party package is
needed, which keeps the entry runnable on a bare grader.

It takes no command-line arguments; the destination directory comes from
the MAKEFUN_OUTPUT_DIR environment variable.
"""

import os
import struct
import sys
from pathlib import Path


BUNDLED = "image.png"
PUBLISHED = "entry.png"
MAXIMUM = 1024 * 1024
EDGE = 1024
SIGNATURE = b"\x89PNG\r\n\x1a\n"


def abort(message):
    """Stop the run with a message on stderr and a failing exit code."""
    print("news-image-20261204: " + message, file=sys.stderr)
    raise SystemExit(1)


def bundle_path():
    """Locate the bundled artwork sitting beside this script."""
    here = Path(__file__).resolve().parent
    found = here / BUNDLED
    if not found.is_file():
        abort("bundled artwork " + BUNDLED + " is missing next to this script")
    return found


def inspect(blob):
    """Refuse the artwork unless it is a 1024x1024 PNG inside the limit."""
    if len(blob) == 0:
        abort("bundled artwork is empty")
    if blob[: len(SIGNATURE)] != SIGNATURE:
        abort("bundled artwork does not start with the PNG signature")
    if len(blob) < 24:
        abort("bundled artwork is too short to carry a PNG header")
    # Bytes 16..24 of a PNG hold the IHDR width and height, big-endian.
    wide, tall = struct.unpack(">II", blob[16:24])
    if wide != EDGE or tall != EDGE:
        abort(
            "bundled artwork is %dx%d, expected %dx%d"
            % (wide, tall, EDGE, EDGE)
        )
    if len(blob) > MAXIMUM:
        abort(
            "bundled artwork is %d bytes, over the %d byte limit"
            % (len(blob), MAXIMUM)
        )


def publish(blob):
    """Write the artwork out and confirm the copy matches byte for byte."""
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not target_dir:
        abort("MAKEFUN_OUTPUT_DIR is not set")
    out = Path(target_dir) / PUBLISHED
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(blob)
    back = out.read_bytes()
    if back != blob:
        abort("written copy does not match the bundled artwork")
    return out


def run():
    """Load the artwork, check it, and publish the verified copy."""
    blob = bundle_path().read_bytes()
    inspect(blob)
    out = publish(blob)
    print("wrote %s (%d bytes)" % (out, len(blob)))


if __name__ == "__main__":
    run()
