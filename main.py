#!/usr/bin/env python3
"""Night Shift Operator — retro-futuristic mission patch (final iteration).

The artwork is a single original illustration card for an autonomous
night-shift AI operator, drawn as a sleeve mission patch in flat
mid-century screen-print style:

* one huge cream robot bust in side profile, its single enormous
  amber-orange visor the brightest shape on the card;
* one thick, continuous teal crescent moon wrapping the right side
  behind the helmet, with a single large four-point star inside its
  curve — the night shift told in two shapes;
* a thick solid cream ring filling almost the whole frame, carrying
  the only lettering, set large: "NIGHT SHIFT" arched along the top
  and "OPERATOR" along the bottom;
* four flat colours only (deep navy, cream, vivid orange, teal),
  no gradients, stitching or small detail, so the emblem and the
  lettering stay readable at sleeve-patch and thumbnail size.

The grader sandbox has no Pillow, so this program uses only the
standard library: it copies the bundled PNG artwork byte for byte to
/output/entry.png and makes it world-readable (0644).
"""

import os
import shutil
import stat
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "assets", "entry.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # gate cap: 1 MiB
MAX_SIDE = 1024  # gate cap: 1024 x 1024 pixels


def check_png(path: str) -> tuple[int, int, int]:
    """Validate the artwork against the gate caps, stdlib only.

    Reads the PNG signature and the IHDR chunk (width and height are
    the first two big-endian 32-bit integers of IHDR data, at byte
    offset 16) and returns (width, height, size_bytes). Raises
    ValueError with a plain message when anything is out of bounds,
    so a broken asset fails loudly here instead of at the gate.
    """
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"artwork is {size} bytes, gate allows 1..{MAX_BYTES}")
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError("artwork is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("artwork PNG has no IHDR chunk first")
    width, height = struct.unpack(">II", header[16:24])
    if not (0 < width <= MAX_SIDE and 0 < height <= MAX_SIDE):
        raise ValueError(f"artwork is {width}x{height}, gate allows up to {MAX_SIDE}x{MAX_SIDE}")
    return width, height, size


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing artwork: {SOURCE}", file=sys.stderr)
        return 1
    try:
        width, height, size = check_png(SOURCE)
    except (OSError, ValueError) as error:
        print(f"artwork check failed: {error}", file=sys.stderr)
        return 1
    print(f"artwork ok: {width}x{height}, {size} bytes")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    os.chmod(OUTPUT, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print(f"wrote {OUTPUT} ({os.path.getsize(OUTPUT)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
