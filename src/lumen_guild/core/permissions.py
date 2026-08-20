"""Centralized Discord permission and context guards."""

from __future__ import annotations

import discord

from lumen_guild.core.embeds import make_embed


async def require_guild(interaction: discord.Interaction) -> bool:
    """Return an ephemeral error outside a guild."""

    if interaction.guild is not None:
        return True
    await interaction.response.send_message(
        embed=make_embed(
            "help",
            "Solo disponible en servidores",
            "Este comando necesita el contexto de un servidor de Discord.",
            success=False,
        ),
        ephemeral=True,
    )
    return False


async def require_permissions(
    interaction: discord.Interaction, **required: bool
) -> bool:
    """Verify member permissions before an action changes server state."""

    if not await require_guild(interaction):
        return False
    member = interaction.user
    permissions = getattr(member, "guild_permissions", None)
    if permissions is None or not all(getattr(permissions, name, False) for name in required):
        readable = ", ".join(name.replace("_", " ") for name in required)
        await interaction.response.send_message(
            embed=make_embed(
                "moderation",
                "Permisos insuficientes",
                f"Necesitas: **{readable}**.",
                success=False,
            ),
            ephemeral=True,
        )
        return False
    return True


def bot_can_manage(actor: discord.Member, target: discord.Member) -> bool:
    """Prevent hierarchy errors and self-targeting for member actions."""

    return actor.id != target.id and target.top_role < actor.top_role
