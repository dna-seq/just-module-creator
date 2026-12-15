"""Measure the listing a JMC_TOOLBOX=layered server shows, with the toolbox's own /4 estimate."""
import asyncio, json, os, sys
os.environ["JMC_TOOLBOX"] = sys.argv[1]
from fastmcp.client import Client
from just_module_creator.server import build_server
async def main():
    async with Client(build_server()) as c:
        tools = await c.list_tools()
        n = sum(len(json.dumps(t.model_dump(mode="json", exclude_none=True))) for t in tools)
        print(sys.argv[1], len(tools), "tools", n, "chars", n // 4, "approx tokens")
asyncio.run(main())
