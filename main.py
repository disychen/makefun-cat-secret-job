#!/usr/bin/env python3
"""The Cat's Secret Job: one frame, one joke.

A deadpan tabby cat runs a midnight barbershop. Standing on a stool
in a barber's apron, scissors and comb in paw, it trims the mane of
a lion who is sweating through the haircut he never should have
booked. No caption is needed: the cape, the clippings on the floor
and the lion's expression tell the whole story.

The artwork ships beside this file as artwork.png (1024x1024, well
under the 1 MiB gate). Running this program validates that PNG and
writes it to /output/entry.png, the path the grader reads. When
/output is not writable (a plain local run), it falls back to an
output/ folder next to this file so the entry can be previewed.
"""

import os
import struct
import sys

MAX_BYTES = 1024 * 1024
MAX_EDGE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def artwork_path():
    """Return the path of the artwork shipped with this program."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "artwork.png")


def read_artwork(path):
    """Read the artwork and check it against the entry gate."""
    with open(path, "rb") as handle:
        data = handle.read()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("artwork.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(
            "artwork.png is %d bytes, over the %d byte gate"
            % (len(data), MAX_BYTES)
        )
    if b"IEND" not in data[-16:]:
        raise ValueError("artwork.png has no IEND chunk; it is truncated")
    # The IHDR chunk follows the 8-byte signature: length, type, then
    # width and height as big-endian 32-bit integers.
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_EDGE or height > MAX_EDGE:
        raise ValueError(
            "artwork.png is %dx%d, over the %d pixel gate"
            % (width, height, MAX_EDGE)
        )
    return data, width, height


def output_path():
    """Pick /output/entry.png, falling back to ./output/entry.png."""
    try:
        os.makedirs("/output", exist_ok=True)
        os.chmod("/output", 0o755)
        probe = os.path.join("/output", ".write-probe")
        with open(probe, "wb") as handle:
            handle.write(b"")
        os.remove(probe)
        return os.path.join("/output", "entry.png")
    except OSError:
        here = os.path.dirname(os.path.abspath(__file__))
        folder = os.path.join(here, "output")
        os.makedirs(folder, exist_ok=True)
        os.chmod(folder, 0o755)
        return os.path.join(folder, "entry.png")


def main():
    data, width, height = read_artwork(artwork_path())
    destination = output_path()
    # Write beside the destination, then rename, so a reader never
    # sees a half-written frame.
    staging = destination + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    # The grader reads outputs as another user: keep the file public.
    os.chmod(staging, 0o644)
    os.replace(staging, destination)
    print(
        "wrote %s (%dx%d PNG, %d bytes)"
        % (destination, width, height, len(data))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
