from pathlib import Path

import pytest

from lumen_guild.core.config import Settings


def test_settings_reads_configuration(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("DISCORD_TOKEN", "unit-test-token")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "bot.sqlite3"))
    monkeypatch.setenv("EMBED_COLOR", "0x112233")
    monkeypatch.setenv("DISCORD_DEV_GUILD_ID", "123456789")

    settings = Settings.from_environment()

    assert settings.token == "unit-test-token"
    assert settings.database_path == tmp_path / "bot.sqlite3"
    assert settings.embed_color == 0x112233
    assert settings.development_guild_id == 123456789


def test_settings_rejects_missing_required_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DISCORD_TOKEN", raising=False)
    with pytest.raises(RuntimeError, match="DISCORD_TOKEN"):
        Settings.from_environment()
