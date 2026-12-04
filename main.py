#!/usr/bin/env python3
"""News Image 4 December 2026, rebuilt from scratch: "The World Today".

The front page is already finished and bundled beside this script as
image.png (1024x1024, 31 stories, 13 scenes). This program does no
drawing and reaches no network: it simply moves that finished page
into the grading directory as entry.png, after proving the file is a
genuine PNG of the right size and inside the size limit, and then
reads the copy back to prove nothing was mangled on the way.

Standard library only. No arguments; the destination comes from the
MAKEFUN_OUTPUT_DIR environment variable.
"""

import os
import struct
import sys

ART_FILE = "image.png"
OUT_NAME = "entry.png"
LIMIT = 1024 * 1024
SIDE = 1024
MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(reason):
    """Print a failure to stderr and exit non-zero."""
    sys.stderr.write("news-image-20261204: " + reason + "\n")
    raise SystemExit(1)


def locate_art():
    """Return the path of the bundled artwork next to this file."""
    base = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(base, ART_FILE)
    if not os.path.isfile(candidate):
        fail("bundled artwork " + ART_FILE + " is not next to this script")
    return candidate


def validate(blob):
    """Refuse anything that is not a 1024x1024 PNG inside the limit."""
    if not blob:
        fail("bundled artwork is empty")
    if blob[: len(MAGIC)] != MAGIC:
        fail("bundled artwork lacks the PNG signature")
    if len(blob) < 24:
        fail("bundled artwork is too short to hold a PNG header")
    # PNG header bytes 16..24 carry width and height, big-endian.
    # The check runs before any write, so a bad bundle fails fast.
    wide, tall = struct.unpack(">II", blob[16:24])
    if (wide, tall) != (SIDE, SIDE):
        fail(
            "bundled artwork is %dx%d, expected %dx%d"
            % (wide, tall, SIDE, SIDE)
        )
    if len(blob) > LIMIT:
        fail(
            "bundled artwork is %d bytes, over the %d byte limit"
            % (len(blob), LIMIT)
        )


def deliver(blob):
    """Write the artwork out and check the copy byte for byte."""
    target = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not target:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(target, exist_ok=True)
    dest = os.path.join(target, OUT_NAME)
    with open(dest, "wb") as handle:
        handle.write(blob)
    with open(dest, "rb") as handle:
        written = handle.read()
    if written != blob:
        fail("written copy does not match the bundled artwork")
    return dest


def main():
    """Copy the verified artwork into the grading directory."""
    with open(locate_art(), "rb") as handle:
        blob = handle.read()
    validate(blob)
    dest = deliver(blob)
    print("wrote %s (%d bytes)" % (dest, len(blob)))


if __name__ == "__main__":
    main()
