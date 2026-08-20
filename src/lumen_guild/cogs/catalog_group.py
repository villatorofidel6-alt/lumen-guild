"""Dynamic Discord application-command groups backed by the public catalogue."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

import discord
from discord import app_commands

from lumen_guild.core.catalog import ActionSpec, actions_for

ActionHandler = Callable[[discord.Interaction, ActionSpec, str | None], Awaitable[None]]


def build_group(category: str, handler: ActionHandler) -> app_commands.Group:
    """Create one Discord slash-command group with every documented subcommand."""

    group = app_commands.Group(name=category, description=f"LumenGuild: {category}")
    for spec in actions_for(category):
        callback = _callback_for(spec, handler)

        command = app_commands.Command(
            name=spec.action,
            description=spec.description_es[:100],
            callback=callback,
        )
        group.add_command(command)
    return group


def _callback_for(spec: ActionSpec, handler: ActionHandler):
    """Bind command metadata in a closure hidden from Discord's option parser."""

    async def callback(interaction: discord.Interaction, payload: str | None = None) -> None:
        await handler(interaction, spec, payload)

    return callback
