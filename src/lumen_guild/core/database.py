"""Small SQLite repository with idempotent schema initialization."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS guild_settings (
  guild_id INTEGER NOT NULL,
  setting_key TEXT NOT NULL,
  setting_value TEXT NOT NULL,
  PRIMARY KEY (guild_id, setting_key)
);
CREATE TABLE IF NOT EXISTS wallets (
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  wallet INTEGER NOT NULL DEFAULT 0 CHECK(wallet >= 0),
  bank INTEGER NOT NULL DEFAULT 0 CHECK(bank >= 0),
  daily_at INTEGER NOT NULL DEFAULT 0,
  weekly_at INTEGER NOT NULL DEFAULT 0,
  work_at INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (guild_id, user_id)
);
CREATE TABLE IF NOT EXISTS inventory (
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  item_name TEXT NOT NULL,
  quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
  PRIMARY KEY (guild_id, user_id, item_name)
);
CREATE TABLE IF NOT EXISTS shop_items (
  guild_id INTEGER NOT NULL,
  item_name TEXT NOT NULL,
  price INTEGER NOT NULL CHECK(price >= 0),
  description TEXT NOT NULL DEFAULT '',
  PRIMARY KEY (guild_id, item_name)
);
CREATE TABLE IF NOT EXISTS moderation_cases (
  case_id INTEGER PRIMARY KEY AUTOINCREMENT,
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  moderator_id INTEGER NOT NULL,
  action TEXT NOT NULL,
  reason TEXT NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS tickets (
  channel_id INTEGER PRIMARY KEY,
  guild_id INTEGER NOT NULL,
  owner_id INTEGER NOT NULL,
  claimed_by INTEGER,
  status TEXT NOT NULL DEFAULT 'open',
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS giveaways (
  giveaway_id INTEGER PRIMARY KEY AUTOINCREMENT,
  guild_id INTEGER NOT NULL,
  channel_id INTEGER NOT NULL,
  message_id INTEGER,
  prize TEXT NOT NULL,
  winner_count INTEGER NOT NULL CHECK(winner_count > 0),
  ends_at INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'active',
  created_by INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS giveaway_entries (
  giveaway_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  PRIMARY KEY (giveaway_id, user_id),
  FOREIGN KEY (giveaway_id) REFERENCES giveaways(giveaway_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS tasks (
  task_id INTEGER PRIMARY KEY AUTOINCREMENT,
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  content TEXT NOT NULL,
  completed INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS notes (
  note_id INTEGER PRIMARY KEY AUTOINCREMENT,
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  content TEXT NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS reminders (
  reminder_id INTEGER PRIMARY KEY AUTOINCREMENT,
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  content TEXT NOT NULL,
  due_at INTEGER NOT NULL,
  delivered INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS reputation (
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  points INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (guild_id, user_id)
);
CREATE TABLE IF NOT EXISTS afk_status (
  guild_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  reason TEXT NOT NULL,
  PRIMARY KEY (guild_id, user_id)
);
"""


class Database:
    """Synchronous SQLite access kept behind explicit transaction boundaries."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_setting(self, guild_id: int, key: str, default: str = "") -> str:
        with self.connection() as conn:
            row = conn.execute(
                "SELECT setting_value FROM guild_settings WHERE guild_id = ? AND setting_key = ?",
                (guild_id, key),
            ).fetchone()
        return default if row is None else str(row["setting_value"])

    def set_setting(self, guild_id: int, key: str, value: str) -> None:
        with self.connection() as conn:
            conn.execute(
                """INSERT INTO guild_settings(guild_id, setting_key, setting_value)
                   VALUES (?, ?, ?)
                   ON CONFLICT(guild_id, setting_key)
                   DO UPDATE SET setting_value = excluded.setting_value""",
                (guild_id, key, value),
            )
