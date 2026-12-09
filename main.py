# Friday 5 PM Hotfix: the sharpest one-line commit message.
#
# The program writes one git commit subject to
# $MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt) and
# nothing else. It is fully deterministic: the line is a constant,
# so every run writes the same bytes.
#
# The line, in two beats:
#   1. what broke -- the Friday 5pm deploy itself took checkout
#      down. The breakage is the hour's own ritual, not some
#      exotic bug: somebody shipped at 5pm on a Friday.
#   2. that it is fixed -- reverted. One word, the whole fix.
# No pun, no exclamation, no ticket noise: a tired engineer
# glancing at the log knows what broke and that it is fixed.
import os
import sys

ENTRY = "fix: Friday 5pm deploy broke checkout, reverted"

# The sealed scorer's gate: 1 to 100 characters, exactly one line.
MIN_CHARS = 1
MAX_CHARS = 100


def validate(line: str) -> str | None:
    """Return an error message when the line breaks the gate, else None."""
    if len(line) < MIN_CHARS or len(line) > MAX_CHARS:
        return (
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(line)}"
        )
    if "\n" in line or "\r" in line:
        return "entry must be exactly one line"
    if not line.strip():
        return "entry must not be only whitespace"
    # A commit subject has no control characters in it: reject
    # anything that is not printable text (tab, NUL and friends
    # would survive the one-line check but corrupt the log line).
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        return "entry must not contain control characters"
    return None


def main() -> int:
    error = validate(ENTRY)
    if error is not None:
        print(error, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    # Only ever create the directory; never chmod it -- in the
    # grader it is root-owned and merely writable, so chmodding it
    # raises PermissionError and fails the run.
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTRY + "\n")
    # The grader collects outputs as another user (uid 65534), so
    # the file itself must be world-readable whatever the umask is.
    os.chmod(target, 0o644)
    # Read it back: a silent partial write must fail loudly.
    with open(target, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    if written != ENTRY + "\n":
        print("entry.txt on disk does not match the entry", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
