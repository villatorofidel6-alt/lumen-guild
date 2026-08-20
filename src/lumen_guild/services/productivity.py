"""Private per-user tasks, notes, and reminders scoped to a guild."""

from __future__ import annotations

from time import time

from lumen_guild.core.database import Database


class ProductivityError(ValueError):
    """Raised when a productivity operation has invalid input or ownership."""


class ProductivityService:
    """Persistence service for productivity tools without external data access."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def add_task(self, guild_id: int, user_id: int, content: str) -> int:
        """Create a personal task."""

        content = content.strip()
        if not content:
            raise ProductivityError("La tarea no puede estar vacía.")
        with self.database.connection() as conn:
            cursor = conn.execute(
                "INSERT INTO tasks(guild_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
                (guild_id, user_id, content[:500], int(time())),
            )
        return int(cursor.lastrowid)

    def tasks(self, guild_id: int, user_id: int) -> list[tuple[int, str, bool]]:
        """List personal tasks in creation order."""

        with self.database.connection() as conn:
            rows = conn.execute(
                "SELECT task_id, content, completed FROM tasks WHERE guild_id = ? AND user_id = ? "
                "ORDER BY completed ASC, task_id ASC",
                (guild_id, user_id),
            ).fetchall()
        return [(int(row["task_id"]), str(row["content"]), bool(row["completed"])) for row in rows]

    def complete_task(self, guild_id: int, user_id: int, task_id: int) -> None:
        """Mark an owned task complete."""

        with self.database.connection() as conn:
            cursor = conn.execute(
                "UPDATE tasks SET completed = 1 WHERE guild_id = ? AND user_id = ? AND task_id = ?",
                (guild_id, user_id, task_id),
            )
            if cursor.rowcount != 1:
                raise ProductivityError("No encontré esa tarea en tu lista.")

    def remove_task(self, guild_id: int, user_id: int, task_id: int) -> None:
        """Delete an owned task."""

        with self.database.connection() as conn:
            cursor = conn.execute(
                "DELETE FROM tasks WHERE guild_id = ? AND user_id = ? AND task_id = ?",
                (guild_id, user_id, task_id),
            )
            if cursor.rowcount != 1:
                raise ProductivityError("No encontré esa tarea en tu lista.")

    def clear_completed(self, guild_id: int, user_id: int) -> int:
        """Remove all completed tasks for one user."""

        with self.database.connection() as conn:
            cursor = conn.execute(
                "DELETE FROM tasks WHERE guild_id = ? AND user_id = ? AND completed = 1",
                (guild_id, user_id),
            )
        return int(cursor.rowcount)

    def add_note(self, guild_id: int, user_id: int, content: str) -> int:
        """Save a personal note."""

        content = content.strip()
        if not content:
            raise ProductivityError("La nota no puede estar vacía.")
        with self.database.connection() as conn:
            cursor = conn.execute(
                "INSERT INTO notes(guild_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
                (guild_id, user_id, content[:1000], int(time())),
            )
        return int(cursor.lastrowid)

    def notes(self, guild_id: int, user_id: int) -> list[tuple[int, str]]:
        """List personal notes."""

        with self.database.connection() as conn:
            rows = conn.execute(
                "SELECT note_id, content FROM notes WHERE guild_id = ? AND user_id = ? ORDER BY note_id DESC",
                (guild_id, user_id),
            ).fetchall()
        return [(int(row["note_id"]), str(row["content"])) for row in rows]

    def add_reminder(self, guild_id: int, user_id: int, minutes: int, content: str) -> int:
        """Save a reminder due a positive number of minutes in the future."""

        if minutes <= 0 or minutes > 43_200:
            raise ProductivityError("Los minutos deben estar entre 1 y 43200.")
        if not content.strip():
            raise ProductivityError("El recordatorio no puede estar vacío.")
        with self.database.connection() as conn:
            cursor = conn.execute(
                "INSERT INTO reminders(guild_id, user_id, content, due_at) VALUES (?, ?, ?, ?)",
                (guild_id, user_id, content.strip()[:500], int(time()) + minutes * 60),
            )
        return int(cursor.lastrowid)

    def reminders(self, guild_id: int, user_id: int) -> list[tuple[int, str, int]]:
        """List pending personal reminders."""

        with self.database.connection() as conn:
            rows = conn.execute(
                "SELECT reminder_id, content, due_at FROM reminders WHERE guild_id = ? AND user_id = ? "
                "AND delivered = 0 ORDER BY due_at ASC",
                (guild_id, user_id),
            ).fetchall()
        return [(int(row["reminder_id"]), str(row["content"]), int(row["due_at"])) for row in rows]

    def remove_reminder(self, guild_id: int, user_id: int, reminder_id: int) -> None:
        """Delete an owned pending reminder."""

        with self.database.connection() as conn:
            cursor = conn.execute(
                "DELETE FROM reminders WHERE guild_id = ? AND user_id = ? AND reminder_id = ?",
                (guild_id, user_id, reminder_id),
            )
            if cursor.rowcount != 1:
                raise ProductivityError("No encontré ese recordatorio en tu lista.")

    def due_reminders(self) -> list[tuple[int, int, str]]:
        """Atomically mark and return reminders due now."""

        now = int(time())
        with self.database.connection() as conn:
            rows = conn.execute(
                "SELECT reminder_id, user_id, content FROM reminders WHERE due_at <= ? AND delivered = 0",
                (now,),
            ).fetchall()
            if rows:
                conn.execute(
                    "UPDATE reminders SET delivered = 1 WHERE due_at <= ? AND delivered = 0", (now,)
                )
        return [(int(row["reminder_id"]), int(row["user_id"]), str(row["content"])) for row in rows]
