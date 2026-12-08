#!/usr/bin/env python3
"""stranger-smile: write the chosen one-liner to /output/entry.txt.

The program writes the exact entry text directly to the output file
(no temporary file plus rename), using explicit UTF-8 encoding, then
forces mode 0644, re-stats the file to confirm mode 0644, and verifies
the written bytes against the pinned char count, byte count and sha256
before exit. It rejects any newline, carriage return, or leading /
trailing whitespace in the entry text.
"""

import hashlib
import os
import stat
import sys

TEXT = "You look like someone who was having a bad day until this sentence showed up — and now you are smiling, aren't you?"

EXPECTED_CHARS = 115
EXPECTED_BYTES = 117
EXPECTED_SHA256 = "db4a71d6056d4f729cb22a04c72f725588e3fd15e1d9e90b8a95d1853af3be42"

OUTPUT_PATH = "/output/entry.txt"


def main() -> None:
    # Reject any newline / carriage return or leading/trailing whitespace:
    # the gate requires 1-280 chars of non-whitespace-only UTF-8 text, and
    # the entry must be exactly one sentence with no trailing newline.
    if "\n" in TEXT or "\r" in TEXT:
        print("ERROR: entry text contains a newline or carriage return",
              file=sys.stderr)
        sys.exit(1)
    if TEXT != TEXT.strip():
        print("ERROR: entry text has leading or trailing whitespace",
              file=sys.stderr)
        sys.exit(1)
    if not TEXT.strip():
        print("ERROR: entry text is empty or whitespace only",
              file=sys.stderr)
        sys.exit(1)

    if len(TEXT) != EXPECTED_CHARS:
        print(f"ERROR: char count {len(TEXT)} != expected {EXPECTED_CHARS}",
              file=sys.stderr)
        sys.exit(1)

    encoded = TEXT.encode("utf-8")
    if len(encoded) != EXPECTED_BYTES:
        print(f"ERROR: byte count {len(encoded)} != expected {EXPECTED_BYTES}",
              file=sys.stderr)
        sys.exit(1)
    if hashlib.sha256(encoded).hexdigest() != EXPECTED_SHA256:
        print("ERROR: in-memory text sha256 does not match pinned value",
              file=sys.stderr)
        sys.exit(1)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(TEXT)

    os.chmod(OUTPUT_PATH, 0o644)

    # Re-stat the output after chmod: fail loudly if the mode is not 0644
    # (e.g. a umask or filesystem quirk silently changed it after chmod).
    # This re-stat is a second, independent check after the write.
    restat = os.stat(OUTPUT_PATH)
    actual_mode = stat.S_IMODE(restat.st_mode)
    if actual_mode != 0o644:
        print(f"ERROR: output mode {oct(actual_mode)} != expected 0o644",
              file=sys.stderr)
        sys.exit(1)
    if restat.st_size != EXPECTED_BYTES:
        print(f"ERROR: output size {restat.st_size} != "
              f"expected {EXPECTED_BYTES} bytes", file=sys.stderr)
        sys.exit(1)

    with open(OUTPUT_PATH, "rb") as f:
        actual = f.read()
    if actual != encoded:
        print("ERROR: output bytes do not match the chosen text",
              file=sys.stderr)
        sys.exit(1)

    digest = hashlib.sha256(actual).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"ERROR: sha256 mismatch: {digest} != {EXPECTED_SHA256}",
              file=sys.stderr)
        sys.exit(1)
    print(f"Wrote {OUTPUT_PATH}: {len(TEXT)} chars, "
          f"sha256 {digest}, mode 0644")


if __name__ == "__main__":
    main()
