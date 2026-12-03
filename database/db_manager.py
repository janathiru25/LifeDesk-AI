
import sqlite3
from datetime import datetime
from config import DATABASE_PATH


def get_connection():
    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority TEXT DEFAULT 'Medium',
                due_date TEXT,
                status TEXT DEFAULT 'Pending',
                created_at TEXT NOT NULL
            )
        """)
        connection.commit()


def add_task(title, description="", priority="Medium", due_date=None):
    title = title.strip()

    if not title:
        raise ValueError("Task title cannot be empty.")

    if priority not in ["High", "Medium", "Low"]:
        raise ValueError("Invalid priority.")

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO tasks
            (title, description, priority, due_date, status, created_at)
            VALUES (?, ?, ?, ?, 'Pending', ?)
        """, (
            title,
            description,
            priority,
            due_date,
            datetime.now().isoformat(timespec="seconds")
        ))
        connection.commit()
        return cursor.lastrowid


def get_all_tasks():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM tasks
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def complete_task(task_id):
    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE tasks SET status = 'Completed'
            WHERE id = ?
        """, (task_id,))
        connection.commit()
        return cursor.rowcount > 0


def delete_task(task_id):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?", (task_id,)
        )
        connection.commit()
        return cursor.rowcount > 0


def get_task_statistics():
    with get_connection() as connection:
        row = connection.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
                SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) AS completed
            FROM tasks
        """).fetchone()

        return {
            "total": row["total"] or 0,
            "pending": row["pending"] or 0,
            "completed": row["completed"] or 0
        }


initialize_database()
