"""Keep CITATION.cff's `version` and `preferred-citation.year` current.

version comes from the latest reachable git tag (leading 'v' stripped),
year from the system clock.
"""

import re
import subprocess
import sys
from datetime import date
from pathlib import Path

CITATION = Path(__file__).resolve().parent.parent / "CITATION.cff"


def latest_tag() -> str | None:
    """
    Gets the latest Git Tag via subprocess
    """
    try:
        out = subprocess.check_output(
            ["git", "describe", "--tags", "--abbrev=0"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    return out.lstrip("v") or None


def update(text: str, version: str | None, year: str) -> str:
    """
    Update the citation file
    """
    lines = text.splitlines(keepends=True)

    if version:
        for i, line in enumerate(lines):
            if re.match(r"^version:", line):
                lines[i] = f"version: '{version}'\n"
                break

    start = next(
        (i for i, l in enumerate(lines) if re.match(r"^preferred-citation:\s*$", l)),
        None,
    )
    if start is not None:
        end = next(
            (j for j in range(start + 1, len(lines)) if re.match(r"^\S", lines[j])),
            len(lines),
        )
        for i in range(start + 1, end):
            m = re.match(r"^(\s+)year:", lines[i])
            if m:
                lines[i] = f"{m.group(1)}year: {year}\n"
                break
        else:
            lines.insert(start + 1, f"  year: {year}\n")

    return "".join(lines)


def main() -> int:
    """
    Main entrypoint
    """
    if not CITATION.is_file():
        print("CITATION.cff not found, skipping")
        return 0

    original = CITATION.read_text(encoding="utf-8")
    updated = update(original, latest_tag(), str(date.today().year))

    if updated == original:
        return 0

    CITATION.write_text(updated, encoding="utf-8")
    print("CITATION.cff updated (version/year). Re-stage and commit again.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
