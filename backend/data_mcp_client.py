import os
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_ROOT = Path(__file__).resolve().parent.parent


async def run_mcp_tool(tool_name, arguments):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(PROJECT_ROOT / "mcp_server" / "data_server.py")],
        cwd=str(PROJECT_ROOT),
        env=os.environ.copy()

    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(tool_name, arguments)

            if result.isError:
                raise Exception(f"{tool_name} failed")

            
            output = "\n".join(
                item.text
                for item in result.content
                if hasattr(item, "text")
            )

            try:
                return json.loads(output)
            except json.JSONDecodeError:
                return output


def call_mcp_tool(tool_name, arguments):
    return asyncio.run(run_mcp_tool(tool_name, arguments))
