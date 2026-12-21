#!/usr/bin/env python3
"""Is upstream's integration doc for a minor accounted for whole in our ledger? (D4)

    uv run python scripts/integration_ledger.py 0.12            # the tag the ledger names
    uv run python scripts/integration_ledger.py 0.12 --tag v0.12.1

Upstream writes `docs/INTEGRATION_0_<minor>.md` in ../just-dna-format for every minor; ours is
`docs/adoption/INTEGRATION_0_<minor>.md`. This reads upstream's doc at the tag (the ledger's
`Read at: vX.Y.Z` line, or `--tag`), takes every heading and every RM/S/D id it names, and reports
each one the ledger does not mention. A reader skips an item; a diff does not. It also counts the
ledger's `owed:` rows: a minor is adopted only when that count is zero (CLAUDE.md §8).

Exit 0: every heading and id is in the ledger and nothing is owed. Exit 1: something is missing or
owed (listed). Exit 2: the doc or the ledger could not be read. Standard library only; it reads the
sibling checkout through `git show`, so it never sees an uncommitted upstream edit.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
#: The sibling checkout beside the main clone (a worktree's ROOT sits under `.worktrees/`, so the
#: main clone is found through git's common directory, not ROOT's parent).
_COMMON = subprocess.run(
    ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
    capture_output=True,
    text=True,
).stdout.strip()
UPSTREAM = (Path(_COMMON).parent if _COMMON else ROOT).parent / "just-dna-format"
IDS = re.compile(r"\b(?:RM|S|D)\d+\b")
TAG_LINE = re.compile(r"^Read at:\s*`?(v\d+\.\d+\.\d+)`?", re.MULTILINE)


def normalize(text: str) -> str:
    """A heading as the ledger may quote it: no markup, one space, lower case."""
    text = re.sub(r"[`*_]", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def upstream_doc(minor: str, tag: str) -> str:
    path = f"docs/INTEGRATION_0_{minor.split('.')[-1]}.md"
    shown = subprocess.run(
        ["git", "-C", str(UPSTREAM), "show", f"{tag}:{path}"],
        capture_output=True,
        text=True,
    )
    if shown.returncode != 0:
        why = shown.stderr.strip()
        sys.exit(f"integration_ledger: cannot read {path} at {tag} in {UPSTREAM}: {why}")
    return shown.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description="Is an integration doc accounted for whole?")
    parser.add_argument("minor", help="the minor, e.g. 0.12")
    parser.add_argument(
        "--tag", help="upstream tag to read the doc at (default: the ledger's `Read at:` line)"
    )
    args = parser.parse_args()

    ledger_path = ROOT / "docs" / "adoption" / f"INTEGRATION_0_{args.minor.split('.')[-1]}.md"
    if not ledger_path.is_file():
        print(f"integration_ledger: no ledger at {ledger_path}", file=sys.stderr)
        return 2
    ledger = ledger_path.read_text(encoding="utf-8")
    tag = args.tag
    if tag is None:
        found = TAG_LINE.search(ledger)
        if found is None:
            name = ledger_path.name
            print(f"integration_ledger: {name} has no `Read at: vX.Y.Z` line", file=sys.stderr)
            return 2
        tag = found.group(1)

    doc = upstream_doc(args.minor, tag)
    lines = doc.splitlines()
    headings = [line.lstrip("#").strip() for line in lines if re.match(r"^#{1,6} ", line)]
    ids = sorted(set(IDS.findall(doc)), key=lambda i: (i.rstrip("0123456789"), len(i), i))

    have = normalize(ledger)
    have_ids = set(IDS.findall(ledger))
    missing_headings = [h for h in headings if normalize(h) not in have]
    missing_ids = [i for i in ids if i not in have_ids]
    owed = [line.strip() for line in ledger.splitlines() if re.search(r"\bowed:", line)]

    where = ledger_path.relative_to(ROOT)
    print(f"{where} against upstream {tag}: {len(headings)} headings, {len(ids)} ids")
    for heading in missing_headings:
        print(f"  heading not in the ledger: {heading}")
    for item in missing_ids:
        print(f"  id not in the ledger: {item}")
    for line in owed:
        print(f"  owed: {line[:160]}")
    print(
        f"missing: {len(missing_headings)} heading(s), {len(missing_ids)} id(s); "
        f"owed: {len(owed)} row(s)"
    )
    return 0 if not (missing_headings or missing_ids or owed) else 1


if __name__ == "__main__":
    sys.exit(main())
