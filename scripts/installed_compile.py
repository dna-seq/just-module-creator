#!/usr/bin/env python3
"""Compile a reference module strict through the INSTALLED plugin copy, as a consumer gets it.

    uv run python scripts/installed_compile.py                 # assets/fto_bmi, strict
    uv run python scripts/installed_compile.py --spec assets/fto_bmi --version 0.48.45

The last step of a release (desk #885): the install comes from GitHub, so this proves the tagged
code starts and compiles where every consumer gets it, not in this checkout. It starts the
installed copy's server over stdio (`uv run --no-sync --no-dev --project <install>`; without
`--no-dev` uv adds the dev packages to that copy's venv) and calls `compile_module` once. The
install path and version come from `~/.claude/plugins/installed_plugins.json`.

Exit 0 when the compile succeeded and the artifact is fully resolved; 1 when it did not; 3 when
the installed version differs from `--version` (or no install is recorded).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INSTALLED = Path.home() / ".claude" / "plugins" / "installed_plugins.json"
PLUGIN = "just-module-creator@just-dna"


def _install(project: Path) -> dict | None:
    entries = json.loads(INSTALLED.read_text())["plugins"].get(PLUGIN, [])
    for entry in entries:
        if entry.get("scope") == "project" and Path(entry.get("projectPath", "")) == project:
            return entry
    return None


def _call(install: Path, tool: str, arguments: dict) -> dict:
    """One tool call through a fresh stdio server; the JSON-RPC result or error."""
    proc = subprocess.Popen(
        [
            "uv",
            "run",
            "--no-sync",
            "--no-dev",
            "--project",
            str(install),
            "just-module-creator",
            "stdio",
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        cwd=install,
    )
    stdin, stdout = proc.stdin, proc.stdout
    assert stdin is not None and stdout is not None

    def send(message: dict) -> None:
        stdin.write(json.dumps(message) + "\n")
        stdin.flush()

    send(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "installed_compile", "version": "0"},
            },
        }
    )
    stdout.readline()
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    send(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": tool, "arguments": arguments},
        }
    )
    answer: dict = {}
    for line in stdout:
        message = json.loads(line)
        if message.get("id") == 2:
            answer = message
            break
    stdin.close()
    proc.wait(timeout=60)
    return answer


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--spec", default="assets/fto_bmi")
    parser.add_argument("--version", help="the version the install must be")
    args = parser.parse_args()

    entry = _install(REPO)
    if entry is None:
        print(f"no project-scope install of {PLUGIN} recorded for {REPO}", file=sys.stderr)
        return 3
    if args.version and entry.get("version") != args.version:
        print(f"installed {entry.get('version')}, wanted {args.version}", file=sys.stderr)
        return 3
    install = Path(entry["installPath"])
    out = Path(tempfile.mkdtemp(prefix="installed_compile_"))
    answer = _call(
        install,
        "compile_module",
        {
            "spec_dir": str((REPO / args.spec).resolve()),
            "output_dir": str(out / "out"),
            "strict": True,
        },
    )
    if "error" in answer:
        print(json.dumps(answer["error"]), file=sys.stderr)
        return 1
    content = (answer.get("result") or {}).get("content") or [{}]
    result = json.loads(content[0].get("text") or "{}")
    print(f"installed {entry.get('version')} at {install}")
    print(
        f"success={result.get('success')} fully_resolved={result.get('fully_resolved')} "
        f"subjects={result.get('resolution_subjects')} errors={result.get('errors')}"
    )
    ok = result.get("success") is True and result.get("fully_resolved") is True
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
