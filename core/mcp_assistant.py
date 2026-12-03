
import re
from datetime import date, timedelta

from core.mcp_client import call_mcp_tool


# =========================================================
# 1. FORMAT TASKS
# =========================================================

def _format_tasks(tasks, status_filter=None):
    """Format tasks returned by the MCP server."""

    if status_filter:
        tasks = [
            task for task in tasks
            if task.get("status", "").lower() == status_filter.lower()
        ]

    if not tasks:
        if status_filter:
            return f"You don't have any {status_filter} tasks."

        return "You don't have any tasks yet."

    lines = ["Here are your tasks:"]

    for task in tasks:
        lines.append(
            f"- ID {task['id']}: {task['title']} | "
            f"{task['status']} | "
            f"{task['priority']} priority | "
            f"Due: {task.get('due_date') or 'No due date'}"
        )

    return "\n".join(lines)


# =========================================================
# 2. EXTRACT TASK TITLE
# =========================================================

def _clean_task_title(title):
    """Remove task metadata without damaging the actual title."""

    # Normalize spaces.
    title = re.sub(r"\s+", " ", title).strip()

    # Remove priority information.
    title = re.sub(
        r"\b(?:with\s+)?(?:high|medium|low)\s+priority\b",
        "",
        title,
        flags=re.IGNORECASE
    )

    # Remove standalone priority words.
    title = re.sub(
        r"\b(?:high|medium|low)\b",
        "",
        title,
        flags=re.IGNORECASE
    )

    # Remove common due-date expressions.
    title = re.sub(
        r"\b(?:today|tomorrow)\b",
        "",
        title,
        flags=re.IGNORECASE
    )

    # Remove incomplete connecting words at the end.
    title = re.sub(
        r"\s+(?:with|by|for|on|at|and|to)$",
        "",
        title,
        flags=re.IGNORECASE
    )

    # Clean punctuation and spaces.
    title = re.sub(r"\s+", " ", title)
    title = title.strip(" .,:;-")

    return title


# =========================================================
# 3. HANDLE TASK REQUESTS
# =========================================================

def handle_task_request(prompt):
    """
    Detect clear task-management commands and execute
    them through the real MCP client.

    Returns:
        str  -> When a task command is recognized.
        None -> When the prompt is normal AI conversation.
    """

    text = prompt.strip()
    lower = text.lower()

    if not text:
        return None

    # -----------------------------------------------------
    # A. LIST TASKS
    # -----------------------------------------------------

    is_list_request = (
        re.search(
            r"\b(show|list|display|view)\b.*\b(tasks?|to[- ]dos?)\b",
            lower
        )
        or re.search(
            r"\bwhat are my (pending |completed )?tasks\b",
            lower
        )
    )

    if is_list_request:

        try:
            tasks = call_mcp_tool("list_tasks")

            if "pending" in lower:
                return _format_tasks(tasks, "pending")

            if "completed" in lower:
                return _format_tasks(tasks, "completed")

            return _format_tasks(tasks)

        except Exception as error:
            return f"I couldn't retrieve your tasks: {error}"

    # -----------------------------------------------------
    # B. COMPLETE TASK
    # -----------------------------------------------------

    complete_match = re.search(
        r"\b(?:complete|finish|mark)\s+"
        r"(?:task\s*)?"
        r"(?:#|id\s*)?(\d+)\s*"
        r"(?:as\s+)?"
        r"(?:completed|complete|done)?\b",
        lower
    )

    if complete_match:

        task_id = int(complete_match.group(1))

        try:
            tasks = call_mcp_tool("list_tasks")

            selected_task = next(
                (
                    task for task in tasks
                    if int(task["id"]) == task_id
                ),
                None
            )

            if not selected_task:
                return f"I couldn't find task ID {task_id}."

            if selected_task["status"].lower() == "completed":
                return (
                    f"Task {task_id}, "
                    f"'{selected_task['title']}', "
                    "is already completed."
                )

            result = call_mcp_tool(
                "complete_task",
                {"task_id": task_id}
            )

            if result.get("success"):
                return (
                    "Task completed successfully!\n\n"
                    f"**{selected_task['title']}** "
                    f"(ID: {task_id}) is now completed."
                )

            return result.get(
                "message",
                "The task could not be completed."
            )

        except Exception as error:
            return f"I couldn't complete that task: {error}"

    # -----------------------------------------------------
    # C. CREATE TASK
    # -----------------------------------------------------

    add_match = re.match(
        r"^\s*(?:please\s+)?"
        r"(?:add|create|make)\s+"
        r"(?:a\s+)?(?:new\s+)?task\b(.*)$",
        text,
        flags=re.IGNORECASE
    )

    if add_match:

        title = add_match.group(1).strip()

        # Remove optional title introducers.
        title = re.sub(
            r"^(?:to|for|called|named)\s+",
            "",
            title,
            flags=re.IGNORECASE
        )

        # Determine priority.
        priority = "Medium"

        priority_match = re.search(
            r"\b(high|medium|low)(?:\s+priority)?\b",
            title,
            flags=re.IGNORECASE
        )

        if priority_match:
            priority = priority_match.group(1).capitalize()

        # Determine due date.
        due_date = None

        if re.search(r"\btoday\b", title, flags=re.IGNORECASE):
            due_date = date.today()

        elif re.search(r"\btomorrow\b", title, flags=re.IGNORECASE):
            due_date = date.today() + timedelta(days=1)

        # Clean the title.
        title = _clean_task_title(title)

        if not title:
            return (
                "Please provide a task title.\n\n"
                "Example: Add a task to study Python "
                "with high priority tomorrow."
            )

        try:
            result = call_mcp_tool(
                "add_task",
                {
                    "title": title,
                    "description": (
                        "Created through LifeDesk AI Assistant"
                    ),
                    "priority": priority,
                    "due_date": str(due_date) if due_date else ""
                }
            )

            if result.get("success"):
                return (
                    "Task created successfully through MCP!\n\n"
                    f"**{title}**\n"
                    f"- Task ID: {result['task_id']}\n"
                    f"- Priority: {priority}\n"
                    f"- Due date: {due_date or 'Not specified'}"
                )

            return result.get(
                "message",
                "Task creation failed."
            )

        except Exception as error:
            return f"I couldn't create your task: {error}"

    # -----------------------------------------------------
    # D. NORMAL AI CONVERSATION
    # -----------------------------------------------------

    # Unrecognized commands are handled by Qwen in app.py.
    return None
