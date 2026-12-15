"""Measure the tool listing a server shows under JMC_TOOLBOX, with the toolbox's own estimate.

The estimate is `tests/test_toolbox.py::test_layering_saves_what_it_claims`'s: each tool's
`model_dump_json(exclude_none=True)` length, summed, divided by 4.
Usage: uv run python layered_size.py layered|flat
"""

import asyncio
import os
import sys

from fastmcp.client import Client

from just_module_creator.server import build_server


async def main(mode: str) -> None:
    async with Client(build_server()) as client:
        tools = await client.list_tools()
        chars = sum(len(t.model_dump_json(exclude_none=True)) for t in tools)
        print(mode, len(tools), "tools", chars, "chars", chars // 4, "approx tokens")


os.environ["JMC_TOOLBOX"] = sys.argv[1]
asyncio.run(main(sys.argv[1]))
