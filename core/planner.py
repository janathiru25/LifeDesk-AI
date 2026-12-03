
from datetime import date, datetime, timedelta

import ollama

from config import OLLAMA_MODEL
from database.db_manager import get_all_tasks


# =========================================================
# 1. GET TASKS AND ORGANIZE THEM
# =========================================================

def get_daily_plan():
    """
    Collect pending tasks and organize them into:
    overdue, due today, and upcoming.
    """

    tasks = get_all_tasks()
    today = date.today()

    pending_tasks = [
        task for task in tasks
        if task.get("status", "").lower() == "pending"
    ]

    overdue = []
    due_today = []
    upcoming = []
    no_deadline = []

    for task in pending_tasks:
        due_date = task.get("due_date")

        if not due_date:
            no_deadline.append(task)
            continue

        try:
            task_date = date.fromisoformat(str(due_date))
        except ValueError:
            no_deadline.append(task)
            continue

        if task_date < today:
            overdue.append(task)

        elif task_date == today:
            due_today.append(task)

        else:
            upcoming.append(task)

    priority_order = {
        "high": 1,
        "medium": 2,
        "low": 3
    }

    def sort_tasks(task_list):
        return sorted(
            task_list,
            key=lambda task: (
                priority_order.get(
                    task.get("priority", "Medium").lower(),
                    2
                ),
                task.get("due_date") or "9999-12-31"
            )
        )

    return {
        "date": today.isoformat(),
        "total_pending": len(pending_tasks),
        "overdue": sort_tasks(overdue),
        "due_today": sort_tasks(due_today),
        "upcoming": sort_tasks(upcoming),
        "no_deadline": sort_tasks(no_deadline)
    }


# =========================================================
# 2. FORMAT TASKS FOR AI
# =========================================================

def _format_tasks_for_ai(plan):
    """Prepare factual task information for Qwen."""

    sections = []

    groups = [
        ("OVERDUE TASKS", plan["overdue"]),
        ("TASKS DUE TODAY", plan["due_today"]),
        ("UPCOMING TASKS", plan["upcoming"]),
        ("TASKS WITHOUT DEADLINES", plan["no_deadline"])
    ]

    for heading, tasks in groups:
        sections.append(f"\n{heading}:")

        if not tasks:
            sections.append("None")
            continue

        for task in tasks:
            sections.append(
                f"- ID: {task['id']}; "
                f"Title: {task['title']}; "
                f"Priority: {task['priority']}; "
                f"Due date: {task.get('due_date') or 'Not specified'}"
            )

    return "\n".join(sections)


# =========================================================
# 3. GENERATE AI DAILY RECOMMENDATIONS
# =========================================================

def generate_daily_recommendations():
    """
    Ask Qwen to recommend an order for pending tasks.

    The AI can recommend a schedule, but it cannot
    modify database tasks or their deadlines.
    """

    plan = get_daily_plan()

    if plan["total_pending"] == 0:
        return (
            "You have no pending tasks!\n\n"
            "Enjoy your free time or add a new task "
            "when you're ready."
        )

    task_information = _format_tasks_for_ai(plan)

    today = date.today().strftime("%A, %d %B %Y")

   
    system_prompt = """
You are the planning assistant inside LifeDesk AI.

Create a practical daily plan using ONLY the task information
provided by the application.

STRICT RULES:

1. Never invent task durations.
2. Never assign hours or minutes to a task.
3. Never invent meetings, commitments or deadlines.
4. Never invent reasons why a task is important.
5. Use the actual task titles and IDs exactly as provided.
6. Prioritize overdue tasks first.
7. Then prioritize tasks due today.
8. Consider High priority before Medium and Low.
9. Keep upcoming tasks separate from today's tasks.
10. Clearly identify tasks without deadlines.
11. Do not claim tasks are completed.
12. Do not change task information.
13. Never recommend scheduling an upcoming task after its due date.
14. Do not change the task order supplied by the application.
15. Do not invent scheduling recommendations such as next week.
16. Do not omit tasks from the supplied task lists.

OUTPUT FORMAT:

# Today's Plan

## 1. Priority Tasks
List tasks in priority order using their exact IDs and titles.

## 2. Recommended Work Order
Explain the suggested order briefly using only known information.

## 3. Tasks Due Today
List tasks whose deadlines are today.

## 4. Upcoming Tasks
List tasks with future deadlines.

## 5. Tasks Without Deadlines
List tasks without due dates.

## 6. Planning Advice
Give short, practical advice without inventing commitments.

Do not include suggested time blocks because task durations
and available working hours have not been provided.
"""


    user_prompt = f"""
Today: {today}

IMPORTANT:
The application has already classified and sorted all tasks.
Preserve the supplied task IDs, titles, priorities and deadlines.

Here are the actual pending tasks:

{task_information}

Create a daily plan using these tasks only.
"""

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            options={
                "temperature": 0.3
            }
        )

        return response["message"]["content"]

    except Exception as error:
        return (
            "I couldn't generate AI recommendations.\n\n"
            f"Error: {error}\n\n"
            "Your task information is still available "
            "in the planner."
        )


# =========================================================
# 4. GET PLANNER SUMMARY
# =========================================================

def get_planner_summary():
    """Return simple statistics for the Daily Planner."""

    plan = get_daily_plan()

    return {
        "total_pending": plan["total_pending"],
        "overdue": len(plan["overdue"]),
        "due_today": len(plan["due_today"]),
        "upcoming": len(plan["upcoming"]),
        "no_deadline": len(plan["no_deadline"])
    }
