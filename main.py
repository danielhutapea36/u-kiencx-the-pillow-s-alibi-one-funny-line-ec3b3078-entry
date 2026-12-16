#!/usr/bin/env python3
"""The Pillow's Alibi: One Funny Line - make.fun bounty entry.

Writes one line in which a pillow defends itself for making its owner
late, to entry.txt in the output directory. Nothing else goes in the
entry: the line is the whole thing.

The line (93 characters):

    My alibi: you were with me all night, asleep in my custody, and I have the drool to prove it.

Stdlib only. Deterministic: the same bytes on every run.
"""

import hashlib
import os
import sys

LINE = "My alibi: you were with me all night, asleep in my custody, and I have the drool to prove it."

# Sealed gate is 1-160 characters; stay well inside it.
MAX_CHARS = 120


def validate_line(line):
    """Reject any line that breaks the entry rules. Raises ValueError."""
    if not isinstance(line, str):
        raise ValueError("line is not text")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError("line must be 1-%d characters, got %d"
                         % (MAX_CHARS, len(line)))
    if line != line.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in line):
        raise ValueError("line must not contain control characters")
    if not any(ch.isalpha() for ch in line):
        raise ValueError("line must contain at least one letter")
    if len(line.encode("utf-8")) > 140:
        raise ValueError("line must be at most 140 bytes in UTF-8, got %d"
                         % len(line.encode("utf-8")))
    if "  " in line:
        raise ValueError("line must not contain double spaces")


def main():
    validate_line(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    # Re-read the file to prove the bytes on disk match the line exactly.
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if on_disk != data:
        raise SystemExit("entry.txt bytes do not match the line")
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %d bytes to %s sha256=%s" % (len(data), path, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
