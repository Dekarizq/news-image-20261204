#!/usr/bin/env python3
"""Publish the bundled front page for the 4 December 2026 news-image bounty.

make.fun's "Sum up 4 December's world news in one image" asks for a single
image that captures the day. The artwork itself — a newspaper front page
titled "The World Today" — already lives in this repository as ``image.png``;
this script is only the delivery mechanism that hands those exact bytes to
the grader.

What the front page shows, for the record: Kim Jong Un crossing back into
North Korea at dawn on Friday after his first state visit to China, saying
ties have reached a "new higher stage"; Kyiv marking Friday a day of
mourning for the 13 killed in three days of Russian daylight strikes; Jared
Kushner filing a defamation suit seeking hundreds of millions over the book
"Princes and Thieves"; Jensen Huang facing hours of public Senate
questioning on AI chips reaching China while prosecutors subpoena Nvidia as
a witness; Gukesh needing a win in Game 9 against Sindarov, who leads 5-3
in Geneva; and India's central bank announcing its rate decision — with the
day's other headlines running in the ticker.

The script is deliberately boring: pure standard library, no network, no
clock, no randomness. It reads the bundled PNG, checks that it is really a
PNG of an allowed size, and writes it to ``$MAKEFUN_OUTPUT_DIR/entry.png``
(falling back to ``/output/entry.png``). Because the bytes are fixed, every
run produces an identical file.
"""

import os
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_DIMENSION = 1024       # bounty limit: at most 1024x1024 pixels
MAX_BYTES = 1024 * 1024    # bounty limit: at most 1 MiB on disk

# The bundled artwork sits next to this script.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ARTWORK_PATH = os.path.join(SCRIPT_DIR, "image.png")


def complain(message: str) -> int:
    """Report a problem on stderr and return a failure exit code."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def read_artwork() -> bytes | None:
    """Return the bundled front-page bytes, or None if they fail checks.

    Checks, in order: the file must exist, it must start with the PNG
    signature, it must be long enough to hold an IHDR chunk, its declared
    width and height must sit within the bounty limits, and the file must
    fit under the 1 MiB limit.
    """
    if not os.path.isfile(ARTWORK_PATH):
        print(f"error: bundled image not found: {ARTWORK_PATH}",
              file=sys.stderr)
        return None

    with open(ARTWORK_PATH, "rb") as handle:
        data = handle.read()

    if not data:
        print("error: bundled image is empty", file=sys.stderr)
        return None

    if not data.startswith(PNG_SIGNATURE):
        print("error: bundled image does not start with the PNG signature",
              file=sys.stderr)
        return None

    if len(data) < 24:
        print("error: bundled image is too short to hold a PNG header",
              file=sys.stderr)
        return None

    # Width and height live in the IHDR chunk as big-endian 32-bit ints
    # right after the 8-byte signature and the 8-byte chunk header.
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(
            f"error: bundled image is {width}x{height}, "
            f"over the {MAX_DIMENSION}x{MAX_DIMENSION} limit",
            file=sys.stderr,
        )
        return None

    if len(data) > MAX_BYTES:
        print(
            f"error: bundled image is {len(data)} bytes, "
            f"over the {MAX_BYTES} byte limit",
            file=sys.stderr,
        )
        return None

    return data


def write_entry(data: bytes) -> int:
    """Write the artwork to the grader's output directory.

    The destination directory is created when needed (the grader may hand
    us a fresh one), and the written file is read back and compared
    byte-for-byte so a truncated write can never pass as success.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    with open(out_path, "wb") as handle:
        handle.write(data)

    with open(out_path, "rb") as handle:
        written = handle.read()
    if written != data:
        return complain("written output does not match the bundled image")

    return 0


def main() -> int:
    """Load the bundled front page and publish it."""
    data = read_artwork()
    if data is None:
        return 1
    return write_entry(data)


if __name__ == "__main__":
    sys.exit(main())
