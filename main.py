#!/usr/bin/env python3
"""Serve the finished picture for the friendly bread-baking robot entry.

The artwork ships beside this script as ``entry.png``. Running the program
simply places a byte-for-byte copy where the judging harness looks for it:
``/output/entry.png``. When that folder cannot be created or written (for
example on a locked-down laptop), the copy lands in ``./output/entry.png``
relative to the current working directory instead, so a local rehearsal
still produces something inspectable.

Only the Python standard library is used, and nothing touches the network.
The result is deterministic: same shipped picture in, same bytes out.
"""

import shutil
import sys
from pathlib import Path

# A real 1024x1024 picture weighs far more than this. Anything lighter is
# almost certainly a truncated download or an empty placeholder, and there
# is no point handing the judges a crumb instead of a loaf.
MINIMUM_PLAUSIBLE_BYTES = 8192


def shipped_picture() -> Path:
    """Locate the artwork that travels with this script."""
    return Path(__file__).resolve().parent / "entry.png"


def check_picture(picture: Path) -> None:
    """Refuse to serve a missing or suspiciously featherweight picture."""
    if not picture.is_file():
        sys.exit(
            "The little robot reached for its portrait and found an empty "
            f"hook: {picture} does not exist, so there is nothing to serve."
        )
    size = picture.stat().st_size
    if size < MINIMUM_PLAUSIBLE_BYTES:
        sys.exit(
            f"The portrait at {picture} weighs only {size} bytes, which is "
            "far too light for a full square picture; it looks truncated, "
            "so this run stops rather than serve a half-baked file."
        )


def destination() -> Path:
    """Pick /output when usable, otherwise a local ./output folder."""
    preferred = Path("/output")
    try:
        preferred.mkdir(parents=True, exist_ok=True)
        probe = preferred / ".write-probe"
        probe.write_bytes(b"ok")
        probe.unlink()
    except OSError:
        fallback = Path.cwd() / "output"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback / "entry.png"
    return preferred / "entry.png"


def main() -> int:
    picture = shipped_picture()
    check_picture(picture)
    target = destination()
    shutil.copyfile(picture, target)
    # A short copy would silently spoil the entry, so confirm the served
    # file kept every byte of the original before declaring success.
    if target.stat().st_size != picture.stat().st_size:
        sys.exit(
            f"The copy at {target} came out a different size from "
            f"{picture}; refusing to call that a finished serving."
        )
    print(f"Served {picture.name} ({picture.stat().st_size} bytes) to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
