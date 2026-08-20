"""Environment-backed configuration with explicit validation."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime settings for one LumenGuild process."""

    token: str
    database_path: Path
    default_locale: str
    embed_color: int
    log_level: str
    development_guild_id: int | None = None

    @classmethod
    def from_environment(cls, *, require_token: bool = True) -> Settings:
        """Load settings without ever logging secrets."""

        load_dotenv()
        raw_token = os.getenv("DISCORD_TOKEN", "").strip()
        if require_token and not raw_token:
            raise RuntimeError(
                "DISCORD_TOKEN is missing. Copy .env.example to .env and set a bot token."
            )

        raw_color = os.getenv("EMBED_COLOR", "0x7C3AED")
        try:
            color = int(raw_color, 0)
        except ValueError as error:
            raise RuntimeError("EMBED_COLOR must be a decimal or 0x-prefixed hexadecimal integer.") from error

        raw_guild_id = os.getenv("DISCORD_DEV_GUILD_ID", "").strip()
        guild_id = int(raw_guild_id) if raw_guild_id else None
        return cls(
            token=raw_token,
            database_path=Path(os.getenv("DATABASE_PATH", "data/lumenguild.sqlite3")),
            default_locale=os.getenv("DEFAULT_LOCALE", "es").lower(),
            embed_color=color,
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
            development_guild_id=guild_id,
        )
