
from mcp.server.fastmcp import FastMCP

from database.db_manager import (
    add_task as db_add_task,
    get_all_tasks,
    complete_task as db_complete_task,
)

# Create the MCP server
mcp = FastMCP("LifeDesk AI Task Manager")


@mcp.tool()
def add_task(
    title: str,
    description: str = "",
    priority: str = "Medium",
    due_date: str = "",
) -> dict:
    """Create a new task in the LifeDesk AI task manager."""

    task_id = db_add_task(
        title=title,
        description=description,
        priority=priority,
        due_date=due_date or None,
    )

    return {
        "success": True,
        "message": "Task created successfully.",
        "task_id": task_id,
        "title": title,
    }


@mcp.tool()
def list_tasks() -> list:
    """Retrieve all tasks saved in LifeDesk AI."""

    tasks = get_all_tasks()

    return tasks


@mcp.tool()
def complete_task(task_id: int) -> dict:
    """Mark a task as completed using its task ID."""

    success = db_complete_task(task_id)

    return {
        "success": success,
        "message": (
            "Task completed successfully."
            if success
            else "Task not found."
        ),
        "task_id": task_id,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
