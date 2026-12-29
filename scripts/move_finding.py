#!/usr/bin/env python3
"""Move a fixed finding from `docs/dogfooding.md` to the top of `docs/previous_issues.md`.

CLAUDE.md §7: findings move, never duplicate. By hand, a scratch helper was rebuilt each
session, and one version swept eleven open findings into the resolved file in a pushed
commit (9a5ce09, put back in 36c75bb). This one refuses that (desk #809).

    uv run python scripts/move_finding.py F284 "fixed here in 0.48.44: ... ·"

The block runs from the finding's `## F<n> —` heading to the next `## ` heading of any kind
(or the end), a trailing `---` dropped. Its first status, whatever it says and however many lines it
wraps over, is replaced by the one given and printed, so nothing it said goes unseen. It runs from
`**Status:**` to the next asset (`Asset`, then its path in backticks), the next ` · **Field:**`, or
the paragraph's end; end the status given with ` ·` when an asset follows. A status that opens with
a bolded sentence, `**Status:** **open, ... .**`, is replaced up to its closing `**`, and what
follows it is kept.
Written only when every guard holds:

- the block carries no finding heading but its own, at any level;
- the open file loses exactly that id, and the resolved file gains exactly it, every other id
  in both kept;
- the id is not already in the resolved file;
- a `**Status:**` was found and replaced.

Exit 0 when moved, 1 when refused (nothing written).
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HEADING = re.compile(r"^#{1,6} (F\d+)\b", re.MULTILINE)
STATUS = re.compile(
    r"\*\*Status:\*\*\s+"
    r"(?P<old>\*\*(?:(?!\n\n)[^*])*[.!]\*\*"
    r"|(?:(?!\n\n).)+?(?=\s+Assets?\s+\[?`|\s+·\s+\*\*[A-Z]|\s*\n\n|\s*\Z))",
    re.DOTALL,
)


class Refused(Exception):
    """A guard did not hold; nothing was written."""


def finding_ids(text: str) -> Counter[str]:
    return Counter(HEADING.findall(text))


def move(open_text: str, resolved_text: str, fid: str, status: str) -> tuple[str, str, str]:
    """The two files' new text and the status replaced, or `Refused` saying which guard failed."""
    start = re.search(rf"^## {re.escape(fid)} —", open_text, re.MULTILINE)
    if start is None:
        raise Refused(f"no `## {fid} —` heading in the open findings")
    if fid in finding_ids(resolved_text):
        raise Refused(f"{fid} is already in the resolved findings")
    nxt = re.compile(r"^## ", re.MULTILINE).search(open_text, start.end())
    end = nxt.start() if nxt else len(open_text)
    block = open_text[start.start() : end].rstrip().removesuffix("---").rstrip()

    inside = finding_ids(block)
    if inside != Counter({fid: 1}):
        others = sorted(k for k in inside if k != fid)
        raise Refused(f"the block for {fid} also carries {', '.join(others) or 'its own id twice'}")
    found = STATUS.search(block)
    if found is None:
        raise Refused(f"{fid} has no `**Status:**` to replace")
    moved = f"{block[: found.start()]}**Status:** {status}{block[found.end() :]}"

    new_open = open_text[: start.start()] + open_text[end:]
    first = re.compile(r"^## ", re.MULTILINE).search(resolved_text)
    at = first.start() if first else len(resolved_text)
    new_resolved = resolved_text[:at] + moved + "\n\n" + resolved_text[at:]

    before_open, after_open = finding_ids(open_text), finding_ids(new_open)
    before_res, after_res = finding_ids(resolved_text), finding_ids(new_resolved)
    if before_open - after_open != Counter({fid: 1}) or after_open - before_open:
        raise Refused(f"the open findings would change by more than {fid}")
    if after_res - before_res != Counter({fid: 1}) or before_res - after_res:
        raise Refused(f"the resolved findings would change by more than {fid}")
    return new_open, new_resolved, found["old"]


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("fid", help="the finding's id, e.g. F284")
    parser.add_argument("status", help="the new status text (replaces the old one whole)")
    parser.add_argument("--open-file", type=Path, default=REPO / "docs" / "dogfooding.md")
    parser.add_argument("--resolved-file", type=Path, default=REPO / "docs" / "previous_issues.md")
    ns = parser.parse_args()
    if not re.fullmatch(r"F\d+", ns.fid):
        parser.error(f"{ns.fid!r} is not a finding id like F284")
    open_text = ns.open_file.read_text(encoding="utf-8")
    resolved_text = ns.resolved_file.read_text(encoding="utf-8")
    try:
        new_open, new_resolved, old = move(open_text, resolved_text, ns.fid, ns.status)
    except Refused as exc:
        print(f"move_finding: refused, nothing written: {exc}", file=sys.stderr)
        return 1
    ns.resolved_file.write_text(new_resolved, encoding="utf-8")
    ns.open_file.write_text(new_open, encoding="utf-8")
    print(f"move_finding: {ns.fid} moved to {ns.resolved_file.name}")
    print(f"the status it replaced: {old}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
