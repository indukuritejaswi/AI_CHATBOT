
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def get_weather_from_mcp(city):

    # Start the Weather MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server/weather_server.py"]
    )


    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            
            await session.initialize()

            
            result = await session.call_tool(
                "get_weather",
                {"city": city}
            )

            
            if result.isError:
                raise Exception("Weather tool failed")

            return result.content[0].text


def call_weather_tool(city):
    return asyncio.run(get_weather_from_mcp(city))
