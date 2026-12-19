#!/usr/bin/env python3
"""Reinstall the plugin at project scope after a release, and undo the noise it leaves (desk #813).

    uv run python scripts/reinstall_plugin.py            # reinstall, then warm the install up
    uv run python scripts/reinstall_plugin.py --no-prepare

The three commands are CLAUDE.md §10's (uninstall, marketplace update, install), at project
scope as this clone's sessions use it. The install rewrites `.claude/settings.json` with its keys
in another order, content equal (§11 calls it noise to restore). The file's bytes are kept before
the first command; afterwards, if what it says is unchanged, those bytes go back and are read
back. A real change to what it says is left alone and named, never undone.

Then the installed version is read from `~/.claude/plugins/installed_plugins.json` and compared
with `pyproject.toml`, and `launch.py prepare` runs in the installed copy (README's warm-up),
which ends "the environment is complete".

**Run it once per release, after the push and the tag:** the install comes from GitHub, and
uninstalling deletes the copy every other seat's server in this clone runs from.

Exit 0 when installed at the version in `pyproject.toml` and prepared; 1 when a command failed;
3 when the installed version differs (GitHub may not have the push yet).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SETTINGS = REPO / ".claude" / "settings.json"
INSTALLED = Path.home() / ".claude" / "plugins" / "installed_plugins.json"
PLUGIN = "just-module-creator@just-dna"
COMMANDS = [
    ["claude", "plugin", "uninstall", PLUGIN, "--scope", "project"],
    ["claude", "plugin", "marketplace", "update", "just-dna"],
    ["claude", "plugin", "install", PLUGIN, "--scope", "project"],
]


def put_back_key_order(path: Path, before: bytes) -> str:
    """Write `before` back when the file now says the same thing in another order."""
    now = path.read_bytes()
    if now == before:
        return "unchanged"
    if json.loads(now) != json.loads(before):
        return "CHANGED in content: read `git diff .claude/settings.json`; left as it is"
    path.write_bytes(before)
    if path.read_bytes() != before:
        return "key order NOT restored: the write did not read back"
    return "key order put back (content was equal)"


def installed_entry() -> dict | None:
    plugins = json.loads(INSTALLED.read_text(encoding="utf-8")).get("plugins", {})
    for entry in plugins.get(PLUGIN, []):
        if entry.get("scope") == "project" and entry.get("projectPath") == str(REPO):
            return entry
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--no-prepare", action="store_true", help="skip launch.py prepare")
    ns = parser.parse_args()

    before = SETTINGS.read_bytes()
    failed = None
    try:
        for cmd in COMMANDS:
            print(f"$ {' '.join(cmd)}", flush=True)
            if subprocess.run(cmd, cwd=REPO, check=False).returncode != 0:
                failed = cmd
                break
    finally:
        print(f"reinstall_plugin: .claude/settings.json {put_back_key_order(SETTINGS, before)}")
    if failed:
        print(f"reinstall_plugin: `{' '.join(failed)}` failed", file=sys.stderr)
        return 1

    project = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    want = project["version"]
    entry = installed_entry()
    got = entry.get("version") if entry else None
    print(f"reinstall_plugin: installed {got}, pyproject.toml {want}")
    if entry is None or got != want:
        return 3
    if ns.no_prepare:
        return 0
    launcher = Path(entry["installPath"]) / "src" / "just_module_creator" / "launch.py"
    cmd = ["uv", "run", "--no-project", "python", "-I", str(launcher), "prepare"]
    print(f"$ {' '.join(cmd)}", flush=True)
    return 0 if subprocess.run(cmd, check=False).returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
