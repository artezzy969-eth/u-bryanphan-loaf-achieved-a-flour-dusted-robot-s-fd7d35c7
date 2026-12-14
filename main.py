#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

The artwork travels with this repository as entry.png (1024x1024, well
under the 1 MiB ceiling). This entrypoint uses only the standard library
-- the grading sandbox has no Pillow -- and republishes those exact
bytes into the output directory, so run after run yields the same file.
"""

import hashlib
import os
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
ONE_MIB = 1024 * 1024


def shipped_picture():
    """Locate entry.png next to this script, wherever the cwd happens to be."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def destination_dir():
    """MAKEFUN_OUTPUT_DIR when the harness sets it, /output otherwise."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fail(message):
    print(message, file=sys.stderr)
    return 1


def main():
    source = shipped_picture()
    if not os.path.isfile(source):
        return fail("entry.png is missing beside main.py")
    size = os.path.getsize(source)
    if size > ONE_MIB:
        return fail(f"entry.png is {size} bytes, over the 1 MiB gate")
    with open(source, "rb") as handle:
        if handle.read(len(PNG_SIGNATURE)) != PNG_SIGNATURE:
            return fail("entry.png does not start with the PNG signature")

    out_dir = destination_dir()
    os.makedirs(out_dir, exist_ok=True)
    final = os.path.join(out_dir, "entry.png")
    staging = os.path.join(out_dir, ".entry.png.partial")
    with open(source, "rb") as src, open(staging, "wb") as dst:
        while True:
            block = src.read(65536)
            if not block:
                break
            dst.write(block)
        dst.flush()
        os.fsync(dst.fileno())
    os.chmod(staging, 0o644)
    os.replace(staging, final)

    if sha256_of(final) != sha256_of(source):
        return fail("copied picture differs from the shipped picture")
    print(f"entry.png written to {final} ({os.path.getsize(final)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
