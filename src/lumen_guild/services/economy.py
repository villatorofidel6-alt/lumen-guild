"""Transactional, per-guild virtual economy operations."""

from __future__ import annotations

from dataclasses import dataclass
from time import time

from lumen_guild.core.database import Database


class EconomyError(ValueError):
    """Raised when a virtual-economy operation is invalid."""


@dataclass(frozen=True, slots=True)
class Wallet:
    """A member wallet scoped to a Discord guild."""

    wallet: int
    bank: int
    daily_at: int
    weekly_at: int
    work_at: int

    @property
    def total(self) -> int:
        """Return wallet plus bank balance."""

        return self.wallet + self.bank


class EconomyService:
    """Persists virtual coins without external payments or real-money features."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def get_wallet(self, guild_id: int, user_id: int) -> Wallet:
        """Read a wallet, creating the account lazily if required."""

        with self.database.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO wallets(guild_id, user_id) VALUES (?, ?)", (guild_id, user_id)
            )
            row = conn.execute(
                "SELECT wallet, bank, daily_at, weekly_at, work_at FROM wallets "
                "WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            ).fetchone()
        assert row is not None
        return Wallet(**dict(row))

    def change_wallet(self, guild_id: int, user_id: int, amount: int, *, bank: bool = False) -> Wallet:
        """Apply a signed balance change while preserving non-negative balances."""

        column = "bank" if bank else "wallet"
        with self.database.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO wallets(guild_id, user_id) VALUES (?, ?)", (guild_id, user_id)
            )
            cursor = conn.execute(
                f"UPDATE wallets SET {column} = {column} + ? "
                f"WHERE guild_id = ? AND user_id = ? AND {column} + ? >= 0",
                (amount, guild_id, user_id, amount),
            )
            if cursor.rowcount != 1:
                raise EconomyError("Saldo insuficiente para completar la operación.")
        return self.get_wallet(guild_id, user_id)

    def move_to_bank(self, guild_id: int, user_id: int, amount: int, *, withdraw: bool = False) -> Wallet:
        """Move coins between a wallet and bank atomically."""

        if amount <= 0:
            raise EconomyError("La cantidad debe ser mayor que cero.")
        source, destination = ("bank", "wallet") if withdraw else ("wallet", "bank")
        with self.database.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO wallets(guild_id, user_id) VALUES (?, ?)", (guild_id, user_id)
            )
            cursor = conn.execute(
                f"UPDATE wallets SET {source} = {source} - ?, {destination} = {destination} + ? "
                f"WHERE guild_id = ? AND user_id = ? AND {source} >= ?",
                (amount, amount, guild_id, user_id, amount),
            )
            if cursor.rowcount != 1:
                raise EconomyError("Saldo insuficiente para completar la operación.")
        return self.get_wallet(guild_id, user_id)

    def transfer(self, guild_id: int, sender_id: int, recipient_id: int, amount: int) -> tuple[Wallet, Wallet]:
        """Transfer virtual coins inside one guild only."""

        if amount <= 0:
            raise EconomyError("La cantidad debe ser mayor que cero.")
        if sender_id == recipient_id:
            raise EconomyError("No puedes transferirte monedas a ti mismo.")
        with self.database.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO wallets(guild_id, user_id) VALUES (?, ?)", (guild_id, sender_id)
            )
            conn.execute(
                "INSERT OR IGNORE INTO wallets(guild_id, user_id) VALUES (?, ?)",
                (guild_id, recipient_id),
            )
            cursor = conn.execute(
                "UPDATE wallets SET wallet = wallet - ? "
                "WHERE guild_id = ? AND user_id = ? AND wallet >= ?",
                (amount, guild_id, sender_id, amount),
            )
            if cursor.rowcount != 1:
                raise EconomyError("Saldo insuficiente para completar la transferencia.")
            conn.execute(
                "UPDATE wallets SET wallet = wallet + ? WHERE guild_id = ? AND user_id = ?",
                (amount, guild_id, recipient_id),
            )
        return self.get_wallet(guild_id, sender_id), self.get_wallet(guild_id, recipient_id)

    def claim(self, guild_id: int, user_id: int, kind: str, reward: int, cooldown_seconds: int) -> tuple[Wallet, int]:
        """Claim a cooldown-based virtual reward and return remaining wait on failure."""

        if kind not in {"daily", "weekly", "work"}:
            raise EconomyError("Tipo de recompensa no reconocido.")
        now = int(time())
        timestamp_column = f"{kind}_at"
        with self.database.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO wallets(guild_id, user_id) VALUES (?, ?)", (guild_id, user_id)
            )
            row = conn.execute(
                "SELECT wallet, bank, daily_at, weekly_at, work_at FROM wallets "
                "WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            ).fetchone()
            assert row is not None
            available_at = int(row[timestamp_column]) + cooldown_seconds
            if now < available_at:
                return Wallet(**dict(row)), available_at - now
            conn.execute(
                f"UPDATE wallets SET wallet = wallet + ?, {timestamp_column} = ? "
                "WHERE guild_id = ? AND user_id = ?",
                (reward, now, guild_id, user_id),
            )
        return self.get_wallet(guild_id, user_id), 0

    def leaderboard(self, guild_id: int, limit: int = 10) -> list[tuple[int, int]]:
        """Return the highest total balances for one guild."""

        with self.database.connection() as conn:
            rows = conn.execute(
                "SELECT user_id, wallet + bank AS total FROM wallets WHERE guild_id = ? "
                "ORDER BY total DESC, user_id ASC LIMIT ?",
                (guild_id, limit),
            ).fetchall()
        return [(int(row["user_id"]), int(row["total"])) for row in rows]

    def add_shop_item(self, guild_id: int, name: str, price: int, description: str) -> None:
        """Create or update a virtual item catalog entry."""

        if not name.strip() or price < 0:
            raise EconomyError("El nombre es obligatorio y el precio no puede ser negativo.")
        with self.database.connection() as conn:
            conn.execute(
                """INSERT INTO shop_items(guild_id, item_name, price, description) VALUES (?, ?, ?, ?)
                   ON CONFLICT(guild_id, item_name) DO UPDATE SET
                     price = excluded.price, description = excluded.description""",
                (guild_id, name.strip()[:80], price, description.strip()[:300]),
            )

    def shop(self, guild_id: int) -> list[tuple[str, int, str]]:
        """List store entries in price order."""

        with self.database.connection() as conn:
            rows = conn.execute(
                "SELECT item_name, price, description FROM shop_items WHERE guild_id = ? "
                "ORDER BY price ASC, item_name ASC",
                (guild_id,),
            ).fetchall()
        return [(str(row["item_name"]), int(row["price"]), str(row["description"])) for row in rows]

    def buy(self, guild_id: int, user_id: int, item_name: str) -> Wallet:
        """Buy one virtual item from the local server shop."""

        with self.database.connection() as conn:
            row = conn.execute(
                "SELECT price FROM shop_items WHERE guild_id = ? AND lower(item_name) = lower(?)",
                (guild_id, item_name.strip()),
            ).fetchone()
            if row is None:
                raise EconomyError("Ese artículo no existe en la tienda.")
            price = int(row["price"])
            conn.execute(
                "INSERT OR IGNORE INTO wallets(guild_id, user_id) VALUES (?, ?)", (guild_id, user_id)
            )
            cursor = conn.execute(
                "UPDATE wallets SET wallet = wallet - ? WHERE guild_id = ? AND user_id = ? AND wallet >= ?",
                (price, guild_id, user_id, price),
            )
            if cursor.rowcount != 1:
                raise EconomyError("No tienes monedas suficientes para esa compra.")
            conn.execute(
                """INSERT INTO inventory(guild_id, user_id, item_name, quantity) VALUES (?, ?, ?, 1)
                   ON CONFLICT(guild_id, user_id, item_name) DO UPDATE SET quantity = quantity + 1""",
                (guild_id, user_id, item_name.strip()),
            )
        return self.get_wallet(guild_id, user_id)

    def inventory(self, guild_id: int, user_id: int) -> list[tuple[str, int]]:
        """List a member's virtual inventory."""

        with self.database.connection() as conn:
            rows = conn.execute(
                "SELECT item_name, quantity FROM inventory WHERE guild_id = ? AND user_id = ? "
                "AND quantity > 0 ORDER BY item_name ASC",
                (guild_id, user_id),
            ).fetchall()
        return [(str(row["item_name"]), int(row["quantity"])) for row in rows]
