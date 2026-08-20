from pathlib import Path

from lumen_guild.core.database import Database
from lumen_guild.services.productivity import ProductivityService


def test_tasks_and_notes_are_private_to_their_owner(tmp_path: Path) -> None:
    database = Database(tmp_path / "productivity.sqlite3")
    database.initialize()
    service = ProductivityService(database)

    task_id = service.add_task(1, 10, "Review pull request")
    service.add_note(1, 10, "Remember threat model")

    assert service.tasks(1, 10) == [(task_id, "Review pull request", False)]
    assert service.tasks(1, 20) == []
    assert service.notes(1, 10) == [(1, "Remember threat model")]
    service.complete_task(1, 10, task_id)
    assert service.tasks(1, 10) == [(task_id, "Review pull request", True)]
