"""The release's registry rehearsal: `registry_check` of a reference module on the polygon.

Run by the lead before every release, after the suite: it drives this checkout's own
`registry_check` tool in-process (no host, no plugin install), so it proves that the
version about to be tagged still passes a publish dry run against the instance authors
rehearse on. It lived in a session's scratchpad until a reboot cleared it (retro of
2026-11-28, desk #511).

    uv run python scripts/release_check.py
    uv run python scripts/release_check.py --spec assets/fto_bmi \
        --namespace test-sheep --name fto_bmi

Needs a saved polygon account owning the namespace (`registry_accounts` lists them). It
spends one dry run from the polygon's smallest rate bucket, so run it once, not in a loop.

Exit 0 when the verdict is true, 1 when false, 3 when it is null or missing: the check did
not run, which is never a pass.
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from fastmcp.client import Client

from just_module_creator.server import build_server
from just_module_creator.settings import Settings

REPO = Path(__file__).resolve().parent.parent


async def _check(spec: Path, namespace: str, name: str) -> dict:
    server = build_server(Settings(offline=False))
    async with Client(server) as client:
        result = await client.call_tool(
            "registry_check",
            {"namespace": namespace, "name": name, "spec_dir": str(spec), "target": "test"},
            raise_on_error=False,
        )
    return result.structured_content or {}


def main() -> int:
    parser = argparse.ArgumentParser(description="registry_check of a module on the polygon")
    parser.add_argument("--spec", default=str(REPO / "assets" / "fto_bmi"))
    parser.add_argument("--namespace", default="test-sheep")
    parser.add_argument("--name", default="fto_bmi")
    args = parser.parse_args()

    payload = asyncio.run(_check(Path(args.spec).resolve(), args.namespace, args.name))
    keys = ("verdict", "success", "message", "rerun_rather_than_fix")
    print(json.dumps({k: payload.get(k) for k in keys}, indent=1))
    verdict = payload.get("verdict")
    if verdict is True:
        return 0
    if verdict is False:
        return 1
    return 3


if __name__ == "__main__":
    sys.exit(main())
