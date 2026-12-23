"""Fastest run-length decoder for the make.fun bounty.

Reads one line of letter+count pairs (a3b2c1) and writes the decoded
string (aaabbc) plus a single newline. No regular expressions: loading
the re module costs more CPU than the decode itself on short lines.

The decode splits the line in two C-level passes instead of walking
it pair by pair in Python:
  - deleting every digit leaves just the letters, in order;
  - turning every letter into a space and splitting leaves just the
    counts, in the same order.
Zipping the two back together gives each run, and bytes repetition
builds it. That measured faster than a byte loop and far faster than
any regex variant on the kit's practice and large examples.
"""

import os
import sys

# One prebuilt single-byte object per byte value, so building a run
# never allocates a fresh bytes([c]) inside the hot loop.
SINGLE = [bytes([value]) for value in range(256)]

# Translation table that blanks every lowercase letter to a space,
# leaving the digits standing alone for split() to pick up as counts.
LETTERS_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz", b" " * 26
)

# Deleting these from the line leaves exactly the run letters.
DIGITS = b"0123456789"


def decode(data: bytes) -> bytes:
    """Decode one run-length line (trailing newline already removed)."""
    letters = data.translate(None, DIGITS)
    counts = map(int, data.translate(LETTERS_TO_SPACE).split())
    runs = [SINGLE[letter] * count for letter, count in zip(letters, counts)]
    return b"".join(runs) + b"\n"


def main() -> None:
    # The grader gives each test as the only file in /input and wants
    # the answer in /output under the same id with a .out suffix.
    # Standard input is empty there, so only fall back to it locally.
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
        answer = decode(data.strip())
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(os.path.join("/output", out_name), "wb") as handle:
            handle.write(answer)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(decode(data.strip()))


if __name__ == "__main__":
    main()
