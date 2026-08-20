from lumen_guild.core.catalog import CATALOG, RAW_CATALOG, actions_for
from lumen_guild.core.embeds import THEME_COLORS


def test_catalog_has_more_than_one_hundred_actions() -> None:
    assert len(CATALOG) == 169
    assert len(CATALOG) > 100


def test_catalog_categories_match_raw_declarations() -> None:
    assert set(spec.category for spec in CATALOG) == set(RAW_CATALOG)
    assert len(actions_for("economy")) == 18
    assert len(actions_for("tickets")) == 8


def test_actions_are_unique_inside_each_group() -> None:
    for category, actions in RAW_CATALOG.items():
        names = [name for name, _ in actions]
        assert len(names) == len(set(names)), category


def test_documented_embed_themes_are_available() -> None:
    assert {"violet", "ocean", "forest", "sunset", "rose", "slate"} <= set(THEME_COLORS)
