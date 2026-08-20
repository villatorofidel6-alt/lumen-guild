import pytest

from lumen_guild.cogs.catalog_group import build_group
from lumen_guild.core.catalog import RAW_CATALOG


async def handler(*_args: object) -> None:
    return None


@pytest.mark.parametrize("category", list(RAW_CATALOG))
def test_every_documented_group_registers_all_its_subcommands(category: str) -> None:
    group = build_group(category, handler)
    assert len(group.commands) == len(RAW_CATALOG[category])
    registered = {command.name for command in group.commands}
    documented = {name for name, _ in RAW_CATALOG[category]}
    assert registered == documented


def test_actions_are_slash_command_ready() -> None:
    group = build_group("economy", handler)
    assert group.name == "economy"
    assert all(command.description for command in group.commands)
