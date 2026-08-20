"""Consistent visual language for LumenGuild responses."""

from __future__ import annotations

from datetime import UTC, datetime

import discord

CATEGORY_STYLE: dict[str, tuple[str, int]] = {
    "config": ("⚙️", 0x64748B),
    "admin": ("🛠️", 0xF97316),
    "moderation": ("🛡️", 0xDC2626),
    "tickets": ("🎫", 0x2563EB),
    "giveaway": ("🎉", 0xDB2777),
    "economy": ("💰", 0xD97706),
    "utility": ("🧰", 0x0891B2),
    "productivity": ("✅", 0x16A34A),
    "community": ("🌐", 0x7C3AED),
    "fun": ("🎲", 0xEC4899),
    "developer": ("💻", 0x4F46E5),
    "security": ("🔐", 0x0F766E),
    "help": ("📚", 0x475569),
}

THEME_COLORS: dict[str, int] = {
    "violet": 0x7C3AED,
    "ocean": 0x0891B2,
    "forest": 0x16A34A,
    "sunset": 0xEA580C,
    "rose": 0xDB2777,
    "slate": 0x475569,
}


def make_embed(
    category: str,
    title: str,
    description: str = "",
    *,
    success: bool | None = None,
    color: int | None = None,
) -> discord.Embed:
    """Create an accessible embed with category-specific color and icon."""

    icon, category_color = CATEGORY_STYLE.get(category, ("✨", 0x7C3AED))
    if success is True:
        category_color = 0x16A34A
    elif success is False:
        category_color = 0xDC2626
    embed = discord.Embed(
        title=f"{icon} {title}",
        description=description,
        color=color if color is not None else category_color,
        timestamp=datetime.now(UTC),
    )
    embed.set_footer(text="LumenGuild • Lumen AI • @villatorofidel6-alt")
    return embed


def add_fields(embed: discord.Embed, fields: list[tuple[str, str, bool]]) -> discord.Embed:
    """Add bounded fields while keeping command handlers concise."""

    for name, value, inline in fields:
        embed.add_field(name=name[:256], value=value[:1024] or "—", inline=inline)
    return embed
