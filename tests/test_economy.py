from pathlib import Path

import pytest

from lumen_guild.core.database import Database
from lumen_guild.services.economy import EconomyError, EconomyService


@pytest.fixture()
def economy(tmp_path: Path) -> EconomyService:
    database = Database(tmp_path / "economy.sqlite3")
    database.initialize()
    return EconomyService(database)


def test_transfer_is_atomic_and_scoped_to_guild(economy: EconomyService) -> None:
    economy.change_wallet(1, 10, 500)
    sender, recipient = economy.transfer(1, 10, 20, 125)

    assert sender.wallet == 375
    assert recipient.wallet == 125
    assert economy.get_wallet(2, 20).total == 0


def test_transfer_rejects_insufficient_balance(economy: EconomyService) -> None:
    with pytest.raises(EconomyError, match="Saldo insuficiente"):
        economy.transfer(1, 10, 20, 1)


def test_rewards_obey_cooldown(economy: EconomyService) -> None:
    wallet, remaining = economy.claim(1, 10, "daily", 100, 86_400)
    assert wallet.wallet == 100
    assert remaining == 0

    wallet, remaining = economy.claim(1, 10, "daily", 100, 86_400)
    assert wallet.wallet == 100
    assert remaining > 0


def test_purchase_tracks_inventory(economy: EconomyService) -> None:
    economy.change_wallet(1, 10, 300)
    economy.add_shop_item(1, "Badge", 125, "A virtual profile badge")
    wallet = economy.buy(1, 10, "badge")

    assert wallet.wallet == 175
    assert economy.inventory(1, 10) == [("badge", 1)]
