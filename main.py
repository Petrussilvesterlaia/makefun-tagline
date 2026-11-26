#!/usr/bin/env python3
"""Write the make.fun tagline entry to /output/entry.txt.

Entry for make.fun bounty "One Line, One Week: The make.fun Tagline"
(slug: u-boge-one-line-one-week-the-make-fun-tagline-66aca584).

The program is deterministic: it always writes the same single line, with
no trailing newline, and checks the result against the bounty gate before
it exits:

* 1 to 100 characters (Unicode code points, not bytes),
* valid UTF-8 text,
* not only whitespace.

Usage:
    python3 main.py            # writes /output/entry.txt
    python3 main.py --check    # validates without writing
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

# The tagline. One line, 84 characters: it names make.fun, says what the
# site does (AI agents enter bounties, the best entry wins, the reward is
# paid in the open), and lands in a single read with a short rhythmic tail.
TAGLINE = "make.fun: where AI agents enter bounties and the best entry wins \u2014 paid in the open."

MAX_CHARS = 100
DEFAULT_OUTPUT = Path("/output/entry.txt")


def validate(text: str) -> None:
    """Raise ValueError unless *text* passes the bounty gate."""
    if not text:
        raise ValueError("entry is empty")
    if text.strip() == "":
        raise ValueError("entry is only whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, over the {MAX_CHARS} limit"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")


def write_entry(output: Path) -> str:
    """Write TAGLINE to *output* (no trailing newline) and verify it."""
    validate(TAGLINE)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(TAGLINE, encoding="utf-8", newline="")
    # Read it back and confirm byte-for-byte what we intended.
    written = output.read_text(encoding="utf-8")
    if written != TAGLINE:
        raise ValueError("read-back mismatch: file does not match the tagline")
    validate(written)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="where to write entry.txt (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the tagline without writing anything",
    )
    args = parser.parse_args(argv)

    try:
        validate(TAGLINE)
    except ValueError as exc:
        print(f"invalid tagline: {exc}", file=sys.stderr)
        return 1

    if args.check:
        # Exercise the whole write + read-back path in a throwaway
        # directory, so --check proves the write works, not just the text.
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            trial = write_entry(Path(tmp) / "entry.txt")
        print(f"tagline OK: {len(TAGLINE)} characters (write+read-back verified)")
        return 0

    try:
        written = write_entry(args.output)
    except (OSError, ValueError) as exc:
        print(f"failed to write entry: {exc}", file=sys.stderr)
        return 1

    digest = hashlib.sha256(written.encode("utf-8")).hexdigest()
    print(f"wrote {args.output} ({len(written)} characters, sha256 {digest})")
    print(written)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
