#!/usr/bin/env python3
"""Which tests can a set of changed files move? For `scripts/push_main.sh`, after a peer's push.

    git diff --name-only HEAD...origin/main | uv run --no-sync python scripts/tests_for.py

Prints one line: `none`, `all`, or the test files to run. It names a subset only for the two trees
the other seats push all day, and `all` for everything else:

- `docs/`: `DOC_READERS`, the tests that read the repository's own documents. `docs/seats` and the
  findings are among what they read (a counted vocabulary in any `docs/**/*.md` fails one).
- `assets/<name>/`: nothing when no test and no source file names `<name>`, else `all`. A probe's
  new directory is the usual case.

`tests/test_release_scripts.py` fails when a test starts reading `docs` and is not listed here.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC_READERS = ("tests/test_manuscript.py", "tests/test_skills.py")


def named_in_code(name: str) -> bool:
    word = re.compile(rf"(?<![\w-]){re.escape(name)}(?![\w-])")
    return any(
        word.search(path.read_text(encoding="utf-8"))
        for tree in ("tests", "src", "scripts")
        for path in (ROOT / tree).rglob("*.py")
    )


def tests_for(paths: list[str]) -> str:
    owed: set[str] = set()
    for path in paths:
        parts = path.split("/")
        if parts[0] == "docs" and len(parts) > 1:
            owed.update(DOC_READERS)
        elif parts[0] == "assets" and len(parts) > 2 and not named_in_code(parts[1]):
            continue
        else:
            return "all"
    return " ".join(sorted(owed)) or "none"


if __name__ == "__main__":
    print(tests_for([line for line in sys.stdin.read().splitlines() if line]))
