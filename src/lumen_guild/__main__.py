"""Command-line entry point for LumenGuild."""

from __future__ import annotations

from lumen_guild.bot import run


def main() -> None:
    """Run the Discord bot using settings from the environment."""

    run()


if __name__ == "__main__":
    main()

