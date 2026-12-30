#!/usr/bin/env python3
"""Is a new test red on the code before the fix? Run it against HEAD's version of the files.

CLAUDE.md §6: never claim a test "would have caught" a bug without running it against the
buggy code. By hand that was four steps (copy aside, check out HEAD's file, run, restore),
done nine times in two days, with the restore the step a session can forget (desk #812).

    uv run python scripts/red_against_head.py src/just_module_creator/dryrun.py \
        -- tests/test_dryrun.py -k cache_remedy

    # the fix is already committed: compare with the commit before it
    uv run python scripts/red_against_head.py --ref 1efe5c1c \
        src/just_module_creator/tools/advanced.py -- tests/test_registry_download.py

Each FILE is replaced by its HEAD version (`--ref`'s, when given) for the second run (a file that
version lacks is taken away). A ref git cannot resolve is refused before anything runs: read as "no
such file", it would take every FILE away and report a red that proves nothing. The test runs twice,
at `nice -n 18`: once on the working tree, once on the older files.

**How HEAD's version is put in place, so other seats in this clone see nothing:** a file under
`src/just_module_creator/` goes into a copy of the package in a temporary folder that
`PYTHONPATH` puts ahead of the editable install; the tracked file is never touched. Any
other file (a skill, an asset a test reads by path) has no such overlay, so it is swapped in
the tree for the run and put back in a `finally`, its bytes checked against a copy kept in
`data/interim/red_against_head/` until the check passes. A seat running tests in the same
seconds could see the old file then; that is the cost the desk question named.

Exit 0 when the test passes on the working tree and fails on HEAD (red, then green); 1 when it
passes on both (it would not have caught the bug); 2 when it fails on the working tree; 3 when
a restore could not be verified (the copy's path is printed).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PACKAGE = Path("src/just_module_creator")
CAPTURE = REPO / "data" / "interim" / "red_against_head"


def _commit(ref: str) -> str | None:
    """The full id of the commit a ref names, or None when it names none here."""
    parsed = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    return parsed.stdout.strip() if parsed.returncode == 0 else None


def _old_bytes(rel: Path, commit: str) -> bytes | None:
    """The commit's bytes for a path, or None when it has no such file."""
    shown = subprocess.run(
        ["git", "-C", str(REPO), "show", f"{commit}:{rel.as_posix()}"],
        capture_output=True,
        check=False,
    )
    return shown.stdout if shown.returncode == 0 else None


def _pytest(args: list[str], env: dict[str, str]) -> int:
    cmd = ["nice", "-n", "18", "uv", "run", "pytest", *args]
    print(f"$ {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, cwd=REPO, env=env, check=False).returncode


def _terminate(signum: int, _frame: object) -> None:
    # A SIGTERM would otherwise end the process without running `finally`, leaving HEAD's file
    # in the tree. Turned into an exception, it unwinds through the restore.
    raise KeyboardInterrupt(f"signal {signum}")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path, help="files to take from HEAD, or --ref")
    parser.add_argument("--ref", default="HEAD", help="the commit to take them from")
    argv = sys.argv[1:]
    if "--" not in argv or argv.index("--") == len(argv) - 1:
        parser.error("name the test after --, e.g. -- tests/test_x.py -k name")
    cut = argv.index("--")
    ns = parser.parse_args(argv[:cut])
    pytest_args = argv[cut + 1 :]

    rels = [Path(os.path.relpath((REPO / f).resolve(), REPO)) for f in ns.files]
    for rel in rels:
        if rel.parts[0] == "..":
            parser.error(f"{rel} is outside this repository")

    commit = _commit(ns.ref)
    if commit is None:
        parser.error(f"--ref {ns.ref} names no commit here")

    base_env = dict(os.environ)
    print("— on the working tree —", flush=True)
    now = _pytest(pytest_args, base_env)
    if now != 0:
        print(f"red_against_head: the test fails on the working tree (pytest exit {now})")
        return 2

    overlaid = [r for r in rels if r.is_relative_to(PACKAGE)]
    swapped = [r for r in rels if not r.is_relative_to(PACKAGE)]
    signal.signal(signal.SIGTERM, _terminate)
    captured: dict[Path, tuple[Path | None, str | None]] = {}
    unverified: list[str] = []
    with tempfile.TemporaryDirectory(prefix="red_against_head_") as tmp:
        env = dict(base_env)
        if overlaid:
            overlay = Path(tmp) / "src"
            shutil.copytree(REPO / PACKAGE, overlay / PACKAGE.name)
            for rel in overlaid:
                target = overlay / rel.relative_to(PACKAGE.parent)
                old = _old_bytes(rel, commit)
                if old is None:
                    target.unlink(missing_ok=True)
                else:
                    target.write_bytes(old)
            env["PYTHONPATH"] = os.pathsep.join(
                [str(overlay), *filter(None, [base_env.get("PYTHONPATH")])]
            )
        try:
            for rel in swapped:
                live = REPO / rel
                if live.exists():
                    CAPTURE.mkdir(parents=True, exist_ok=True)
                    copy = CAPTURE / rel.as_posix().replace("/", "__")
                    data = live.read_bytes()
                    copy.write_bytes(data)
                    digest = hashlib.sha256(data).hexdigest()
                    if hashlib.sha256(copy.read_bytes()).hexdigest() != digest:
                        raise SystemExit(f"red_against_head: the copy of {rel} did not read back")
                    captured[rel] = (copy, digest)
                else:
                    captured[rel] = (None, None)
                old = _old_bytes(rel, commit)
                if old is None:
                    live.unlink(missing_ok=True)
                else:
                    live.write_bytes(old)
            print(f"— on {ns.ref}'s version of " + ", ".join(map(str, rels)) + " —", flush=True)
            before = _pytest(pytest_args, env)
        finally:
            for rel, (copy, digest) in captured.items():
                live = REPO / rel
                if copy is None:
                    live.unlink(missing_ok=True)
                    continue
                shutil.copyfile(copy, live)
                if hashlib.sha256(live.read_bytes()).hexdigest() == digest:
                    copy.unlink()
                else:
                    unverified.append(f"{rel} (its copy: {copy})")
    if unverified:
        print("red_against_head: restore NOT verified for " + "; ".join(unverified))
        return 3
    if before == 0:
        print(
            f"red_against_head: the test PASSES on {ns.ref} too: it would not have caught the bug"
        )
        return 1
    print(f"red_against_head: red on {ns.ref} (pytest exit {before}), green on the working tree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
