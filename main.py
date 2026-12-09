#!/usr/bin/env python3
"""The Funniest Thing Your Phone Would Say — entry program.

Writes one line, in the phone's own voice, to <output_dir>/entry.txt.

Deterministic, Python 3 stdlib only: no network, no randomness, no
clock or date. The output directory comes from sys.argv[1] when given,
then the MAKEFUN_OUTPUT_DIR environment variable, then "/output".
"""

import os
import sys

LINE = "I'm at 1% and this is how I go: not in battle, but staring at your ex's vacation photos."


def main() -> int:
    text = LINE + "\n"

    # Gate guards: 1-200 characters including the trailing newline,
    # exactly one line, not only whitespace, pure UTF-8.
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError:
        print("entry is not valid UTF-8", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= 200:
        print("entry must be 1-200 characters including newline", file=sys.stderr)
        return 1
    if text.count("\n") != 1 or not text.endswith("\n"):
        print("entry must be exactly one line", file=sys.stderr)
        return 1
    if not text.strip():
        print("entry must not be only whitespace", file=sys.stderr)
        return 1

    if len(sys.argv) > 1:
        out_dir = sys.argv[1]
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    # os.open alone does not guarantee mode 644 under a restrictive
    # umask, so force it with os.fchmod after opening.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.fchmod(fd, 0o644)
        os.write(fd, data)
    finally:
        os.close(fd)

    # Read-back verification: confirm what landed on disk is byte-for-byte
    # the intended entry (text + trailing newline). A failed or truncated
    # write must fail loudly instead of silently shipping a broken entry.
    with open(path, "rb") as f:
        written = f.read()
    if written != data:
        print("entry.txt read-back mismatch", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
