#!/usr/bin/env python3
"""Is upstream's integration doc for a minor accounted for whole in our ledger? (D4)

    uv run python scripts/integration_ledger.py 0.12            # the ref the ledger names
    uv run python scripts/integration_ledger.py 0.12 --tag v0.12.1
    uv run python scripts/integration_ledger.py 0.39 --upstream registry
    uv run python scripts/integration_ledger.py --claim "just-dna 0.15 adopted"  # release.sh

Two upstreams write integration notes this repository receives (LEAD.md): just-dna-format (format,
compiler, enricher) writes `docs/INTEGRATION_0_<minor>.md` in ../just-dna-format, ledgered here
as `docs/adoption/INTEGRATION_0_<minor>.md`; just-dna-registry writes the same name in
../just-dna-registry, ledgered as `docs/adoption/REGISTRY_0_<minor>.md`. This reads upstream's doc
at the ledger's `Read at:` ref (a tag `vX.Y.Z`, or a commit when the note was written after its
tag, as registry 0.39's was) or `--tag`, takes every heading and every id it names, and reports
each one the ledger does not mention. Ids are RM/S/D for both; for the registry also its verified
gaps `V<n>`, since several of them change what a routed tool here answers. A reader skips an item;
a diff does not. It also counts the ledger's `owed:` rows: a minor is adopted only when that count
is zero (CLAUDE.md §8).

`--claim TEXT` checks the ledger of every upstream minor the text names (`0.15` or `0.15.3`, of
either upstream; this package's own version is not one), and every ledger in docs/adoption when it
names none. A named minor with no ledger fails: nothing accounts for it. So does a ledger read at
another tag than the version uv.lock installs of that minor.

Exit 0: every heading and id is in the ledger and nothing is owed. Exit 1: something is missing or
owed (listed). Exit 2: the doc or the ledger could not be read. Standard library only; it reads the
sibling checkout through `git show`, so it never sees an uncommitted upstream edit.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
#: The sibling checkout beside the main clone (a worktree's ROOT sits under `.worktrees/`, so the
#: main clone is found through git's common directory, not ROOT's parent).
_COMMON = subprocess.run(
    ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
    capture_output=True,
    text=True,
).stdout.strip()
SOURCES = (Path(_COMMON).parent if _COMMON else ROOT).parent
#: Per upstream: its sibling checkout, our ledger's file-name prefix, and the ids its notes use.
UPSTREAMS: dict[str, tuple[str, str, re.Pattern[str]]] = {
    "format": ("just-dna-format", "INTEGRATION", re.compile(r"\b(?:RM|S|D)\d+\b")),
    "registry": ("just-dna-registry", "REGISTRY", re.compile(r"\b(?:RM|S|D|V)\d+\b")),
}
TAG_LINE = re.compile(r"^Read at:\s*`?(v\d+\.\d+\.\d+|[0-9a-f]{7,40})`?", re.MULTILINE)


def normalize(text: str) -> str:
    """A heading as the ledger may quote it: no markup, one space, lower case."""
    text = re.sub(r"[`*_]", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


class Unreadable(Exception):
    """The doc or the ledger could not be read; nothing was compared."""


def upstream_doc(upstream: Path, minor: str, tag: str) -> str:
    path = f"docs/INTEGRATION_0_{minor.split('.')[-1]}.md"
    shown = subprocess.run(
        ["git", "-C", str(upstream), "show", f"{tag}:{path}"],
        capture_output=True,
        text=True,
    )
    if shown.returncode != 0:
        why = shown.stderr.strip()
        raise Unreadable(f"cannot read {path} at {tag} in {upstream}: {why}")
    return shown.stdout


def check(
    minor: str,
    upstream_name: str,
    *,
    tag: str | None = None,
    upstream_dir: Path | None = None,
    ledger_path: Path | None = None,
) -> bool:
    """Print what the ledger leaves out or owes; True when that is nothing."""
    checkout, prefix, ids_pattern = UPSTREAMS[upstream_name]
    upstream = upstream_dir or SOURCES / checkout
    name = f"{prefix}_0_{minor.split('.')[-1]}.md"
    ledger_path = ledger_path or ROOT / "docs" / "adoption" / name
    if not ledger_path.is_file():
        raise Unreadable(f"no ledger at {ledger_path}")
    ledger = ledger_path.read_text(encoding="utf-8")
    if tag is None:
        found = TAG_LINE.search(ledger)
        if found is None:
            raise Unreadable(f"{ledger_path.name} has no `Read at: vX.Y.Z` line")
        tag = found.group(1)

    doc = upstream_doc(upstream, minor, tag)
    lines = doc.splitlines()
    headings = [line.lstrip("#").strip() for line in lines if re.match(r"^#{1,6} ", line)]
    ids = sorted(set(ids_pattern.findall(doc)), key=lambda i: (i.rstrip("0123456789"), len(i), i))

    have = normalize(ledger)
    have_ids = set(ids_pattern.findall(ledger))
    missing_headings = [h for h in headings if normalize(h) not in have]
    missing_ids = [i for i in ids if i not in have_ids]
    # Any line with "owed:", plus a table row whose state (its last cell) opens with "owed" or
    # points elsewhere ("owed there", "owed above"): 0.15's pointer rows read "owed there" while
    # the rows they named said carried, and the `owed:`-only match counted none of them.
    # "none owed" and "not owed by this adoption" stay uncounted.
    owed = [
        line.strip()
        for line in ledger.splitlines()
        if re.search(r"\bowed:", line)
        or (
            line.lstrip().startswith("|")
            and re.search(
                r"^\s*owed\b|\bowed (?:there|above|below)\b",
                line.strip().strip("|").rsplit("|", 1)[-1],
            )
        )
    ]

    where = ledger_path.relative_to(ROOT) if ledger_path.is_relative_to(ROOT) else ledger_path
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
    return not (missing_headings or missing_ids or owed)


def locked(upstream_name: str) -> str | None:
    """The newest version of that upstream's packages in uv.lock."""
    names = {
        "format": {"just-dna-format", "just-dna-compiler", "just-dna-enricher"},
        "registry": {"just-dna-registry"},
    }[upstream_name]
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    found = [p["version"] for p in lock["package"] if p["name"] in names]
    return max(found, key=lambda v: [int(n) for n in v.split(".")], default=None)


def read_at_lock(minor: str, upstream_name: str) -> bool:
    """False, said, when the lock holds this minor at another version than its ledger read (D4)."""
    version = locked(upstream_name)
    if version is None or version.rsplit(".", 1)[0] != minor:
        return True  # a past minor: the lock has moved on from it
    name = f"{UPSTREAMS[upstream_name][1]}_{minor.replace('.', '_')}.md"
    path = ROOT / "docs" / "adoption" / name
    ref = TAG_LINE.search(path.read_text(encoding="utf-8"))
    if ref is None or not ref.group(1).startswith("v") or ref.group(1) == f"v{version}":
        return True
    print(f"  {path.name} was read at {ref.group(1)}, and the lock installs {version}")
    return False


def claimed(text: str) -> list[tuple[str, str]]:
    """The (minor, upstream) ledgers a sentence claiming an adoption rests on."""
    ledgers = {
        (f"0.{path.stem.rsplit('_', 1)[-1]}", name)
        for name, (_, prefix, _) in UPSTREAMS.items()
        for path in (ROOT / "docs" / "adoption").glob(f"{prefix}_0_*.md")
    }
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    own = project["version"].rsplit(".", 1)[0]
    # Only a full version of ours (`0.48.72`) is ours; a bare `0.48` claims an upstream's minor.
    text = re.sub(rf"(?<![\d.])v?{re.escape(own)}\.\d+", "", text)
    minors = {f"0.{n}" for n in re.findall(r"(?<![\d.])v?0\.(\d+)(?!\d)", text)}
    if minors:
        known = {minor for minor, _ in ledgers}
        without = sorted(minors - known)
        if without:
            raise Unreadable(f"no ledger in docs/adoption for {', '.join(without)}")
        ledgers = {pair for pair in ledgers if pair[0] in minors}
    if not ledgers:
        raise Unreadable("no ledger in docs/adoption")
    return sorted(ledgers, key=lambda pair: (pair[1], int(pair[0].split(".")[1])))


def main() -> int:
    parser = argparse.ArgumentParser(description="Is an integration doc accounted for whole?")
    parser.add_argument("minor", nargs="?", help="the minor, e.g. 0.12")
    parser.add_argument("--claim", help="check every ledger this sentence rests on (see above)")
    parser.add_argument(
        "--tag",
        help="upstream tag or commit to read the doc at (default: the ledger's `Read at:` line)",
    )
    parser.add_argument(
        "--upstream",
        choices=sorted(UPSTREAMS),
        default="format",
        help="whose note (default: format)",
    )
    parser.add_argument(
        "--upstream-dir", type=Path, help="the upstream checkout (default: sibling)"
    )
    parser.add_argument("--ledger", type=Path, help="the ledger file (default: docs/adoption/...)")
    args = parser.parse_args()
    if (args.minor is None) == (args.claim is None):
        parser.error("give a minor, or --claim TEXT")

    try:
        if args.claim is not None:
            # A list, not a generator: every unwhole ledger is named, not only the first.
            whole = all([check(*pair) & read_at_lock(*pair) for pair in claimed(args.claim)])
        else:
            whole = check(
                args.minor,
                args.upstream,
                tag=args.tag,
                upstream_dir=args.upstream_dir,
                ledger_path=args.ledger,
            )
    except Unreadable as exc:
        print(f"integration_ledger: {exc}", file=sys.stderr)
        return 2
    return 0 if whole else 1


if __name__ == "__main__":
    sys.exit(main())
