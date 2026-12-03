
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def _run_mcp_tool(tool_name, arguments=None):
    """Connect to the MCP server and execute one tool."""

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.task_server"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments or {}
            )

            if result.isError:
                raise RuntimeError(
                    f"MCP tool '{tool_name}' returned an error."
                )

            if result.structuredContent is not None:
                return result.structuredContent

            values = []

            for item in result.content:
                if hasattr(item, "text"):
                    try:
                        values.append(json.loads(item.text))
                    except json.JSONDecodeError:
                        values.append(item.text)

            if tool_name == "list_tasks":
                return values

            if len(values) == 1:
                return values[0]

            return values


def call_mcp_tool(tool_name, arguments=None):
    """Synchronous interface for Streamlit."""

    return asyncio.run(
        _run_mcp_tool(tool_name, arguments)
    )


def get_mcp_tools():
    """Discover tools exposed by the MCP server."""

    async def discover():
        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server.task_server"],
        )

        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.list_tools()

                return [
                    {
                        "name": tool.name,
                        "description": tool.description or ""
                    }
                    for tool in result.tools
                ]

    return asyncio.run(discover())
