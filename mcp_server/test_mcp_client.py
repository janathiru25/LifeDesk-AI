
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def get_tool_data(result):
    """Extract structured data returned by an MCP tool."""
    if result.structuredContent:
        return result.structuredContent

    for item in result.content:
        if hasattr(item, "text"):
            return json.loads(item.text)

    raise RuntimeError("No usable data returned by MCP tool.")


async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.task_server"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            print("\n1. Testing list_tasks...")
            result = await session.call_tool("list_tasks", {})
            print("Existing tasks:", result.content)

            print("\n2. Testing add_task...")
            result = await session.call_tool(
                "add_task",
                {
                    "title": "MCP Integration Test",
                    "description": "Testing LifeDesk MCP tools",
                    "priority": "Low",
                    "due_date": "",
                },
            )

            added_task = get_tool_data(result)
            print("Add result:", added_task)

            task_id = added_task["task_id"]

            print("\n3. Testing complete_task...")
            result = await session.call_tool(
                "complete_task",
                {"task_id": task_id},
            )

            print("Complete result:", get_tool_data(result))

            print("\n4. Verifying final task list...")
            result = await session.call_tool("list_tasks", {})
            print("Final tasks:", result.content)

            print("\nAll MCP tool tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
