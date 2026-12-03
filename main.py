"""Entry program for the news-image 3 December 2026 bounty.

The front page image was drawn during the build session and is stored in
this repo as entry.png, right next to this file. This program does not
draw anything: it only copies that finished image into the grader's
output directory. Because it is a plain byte copy, two runs always
produce identical bytes.

Only the Python standard library is used, so it runs in a bare Python
3.13 container with nothing installed beforehand.
"""

import os
import sys
from pathlib import Path

MAX_BYTES = 1_048_576


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"entry.png not found next to {__file__}", file=sys.stderr)
        return 1
    data = source.read_bytes()
    if len(data) >= MAX_BYTES:
        print(
            f"entry.png is {len(data)} bytes, over the 1 MiB limit",
            file=sys.stderr,
        )
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    print(f"wrote {target} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
