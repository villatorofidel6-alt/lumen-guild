"""Discord client and command dispatch for LumenGuild."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import io
import json
import logging
import random
import secrets
import time
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import discord
from discord import app_commands
from discord.ext import tasks

from lumen_guild import __version__
from lumen_guild.cogs.catalog_group import build_group
from lumen_guild.core.catalog import CATALOG, RAW_CATALOG, ActionSpec
from lumen_guild.core.config import Settings
from lumen_guild.core.database import Database
from lumen_guild.core.embeds import THEME_COLORS, add_fields, make_embed
from lumen_guild.core.permissions import bot_can_manage, require_guild, require_permissions
from lumen_guild.services.economy import EconomyError, EconomyService
from lumen_guild.services.productivity import ProductivityError, ProductivityService

LOGGER = logging.getLogger("lumenguild")


def _parts(payload: str | None, expected: int = 1) -> list[str]:
    """Split a documented `|` payload and pad missing values."""

    values = [part.strip() for part in (payload or "").split("|")]
    return (values + [""] * max(0, expected - len(values)))[:expected]


def _positive_int(value: str, *, maximum: int = 100_000) -> int:
    """Parse a bounded positive integer from a command payload."""

    result = int(value.strip())
    if result <= 0 or result > maximum:
        raise ValueError(f"El número debe estar entre 1 y {maximum}.")
    return result


def _timestamp() -> int:
    """Return a UTC Unix timestamp."""

    return int(time.time())


class LumenGuildBot(discord.Client):
    """A safe, modular Discord bot centered on application commands."""

    def __init__(self, settings: Settings) -> None:
        intents = discord.Intents.default()
        intents.members = True
        super().__init__(intents=intents, allowed_mentions=discord.AllowedMentions.none())
        self.settings = settings
        self.database = Database(settings.database_path)
        self.economy = EconomyService(self.database)
        self.productivity = ProductivityService(self.database)
        self.tree = app_commands.CommandTree(self)
        self._groups_loaded = False
        self._views_registered = False

    async def setup_hook(self) -> None:
        """Initialize local data, register all groups, and synchronize commands."""

        self.database.initialize()
        if not self._groups_loaded:
            for category in RAW_CATALOG:
                self.tree.add_command(build_group(category, self.dispatch))
            self._groups_loaded = True
        if not self._views_registered:
            self.add_view(TicketPanel(self))
            self._views_registered = True
        if self.settings.development_guild_id:
            guild = discord.Object(id=self.settings.development_guild_id)
            self.tree.copy_global_to(guild=guild)
            synced = await self.tree.sync(guild=guild)
            LOGGER.info("Synced %d top-level command groups to development guild.", len(synced))
        else:
            synced = await self.tree.sync()
            LOGGER.info("Synced %d top-level command groups globally.", len(synced))
        self.reminder_loop.start()

    async def close(self) -> None:
        """Stop local background loops before closing the gateway connection."""

        if self.reminder_loop.is_running():
            self.reminder_loop.cancel()
        await super().close()

    async def on_ready(self) -> None:
        """Log ready state without exposing private configuration."""

        LOGGER.info("LumenGuild logged in as %s (%s)", self.user, self.user.id if self.user else "unknown")

    @tasks.loop(seconds=30)
    async def reminder_loop(self) -> None:
        """Deliver due opt-in reminders as direct messages."""

        for _, user_id, content in self.productivity.due_reminders():
            user = self.get_user(user_id)
            if user is None:
                try:
                    user = await self.fetch_user(user_id)
                except discord.HTTPException:
                    continue
            try:
                await user.send(embed=make_embed("productivity", "Recordatorio", content, success=True))
            except discord.Forbidden:
                LOGGER.info("Could not deliver reminder to user %s; direct messages are closed.", user_id)

    @reminder_loop.before_loop
    async def before_reminder_loop(self) -> None:
        """Wait for Discord readiness before using cached users."""

        await self.wait_until_ready()

    async def dispatch(
        self, interaction: discord.Interaction, spec: ActionSpec, payload: str | None
    ) -> None:
        """Route every documented slash action to a concrete, category-specific behavior."""

        try:
            if spec.category == "economy":
                await self._economy(interaction, spec.action, payload)
            elif spec.category == "tickets":
                await self._tickets(interaction, spec.action, payload)
            elif spec.category == "giveaway":
                await self._giveaway(interaction, spec.action, payload)
            elif spec.category == "moderation":
                await self._moderation(interaction, spec.action, payload)
            elif spec.category == "admin":
                await self._admin(interaction, spec.action, payload)
            elif spec.category == "config":
                await self._config(interaction, spec.action, payload)
            elif spec.category == "productivity":
                await self._productivity(interaction, spec.action, payload)
            elif spec.category == "utility":
                await self._utility(interaction, spec.action, payload)
            elif spec.category == "community":
                await self._community(interaction, spec.action, payload)
            elif spec.category == "fun":
                await self._fun(interaction, spec.action, payload)
            elif spec.category == "developer":
                await self._developer(interaction, spec.action, payload)
            elif spec.category == "security":
                await self._security(interaction, spec.action, payload)
            else:
                await self._help(interaction, spec.action, payload)
        except (ValueError, EconomyError, ProductivityError) as error:
            await self._error(interaction, str(error))
        except discord.Forbidden:
            await self._error(
                interaction,
                "Discord rechazó la acción. Revisa la jerarquía de roles y los permisos del bot.",
            )
        except discord.HTTPException:
            LOGGER.exception("Discord API error in %s/%s", spec.category, spec.action)
            await self._error(interaction, "Discord no pudo completar la acción en este momento.")
        except Exception:
            LOGGER.exception("Unhandled error in %s/%s", spec.category, spec.action)
            await self._error(interaction, "Ocurrió un error inesperado; el evento se registró de forma segura.")

    async def _send(
        self,
        interaction: discord.Interaction,
        category: str,
        title: str,
        description: str = "",
        *,
        fields: list[tuple[str, str, bool]] | None = None,
        ephemeral: bool = False,
        success: bool | None = None,
        file: discord.File | None = None,
        view: discord.ui.View | None = None,
    ) -> None:
        """Send a single consistent interaction response."""

        theme_color = None
        if interaction.guild_id is not None:
            theme = self.database.get_setting(interaction.guild_id, "theme", "").lower()
            theme_color = THEME_COLORS.get(theme)
        embed = make_embed(category, title, description, success=success, color=theme_color)
        if fields:
            add_fields(embed, fields)
        if interaction.response.is_done():
            await interaction.followup.send(embed=embed, ephemeral=ephemeral, file=file, view=view)
        else:
            await interaction.response.send_message(embed=embed, ephemeral=ephemeral, file=file, view=view)

    async def _error(self, interaction: discord.Interaction, description: str) -> None:
        """Send a safe, ephemeral error embed."""

        await self._send(interaction, "help", "No se pudo completar", description, ephemeral=True, success=False)

    @staticmethod
    def _guild_id(interaction: discord.Interaction) -> int:
        """Read a guaranteed guild id after a guild guard."""

        assert interaction.guild_id is not None
        return interaction.guild_id

    async def _config(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Handle server settings and setting previews."""

        if not await require_guild(interaction):
            return
        guild_id = self._guild_id(interaction)
        values = _parts(payload, 2)
        setting_actions = {
            "language": "language",
            "theme": "theme",
            "timezone": "timezone",
            "log-channel": "log_channel",
            "mod-log-channel": "mod_log_channel",
            "welcome-channel": "welcome_channel",
            "welcome-message": "welcome_message",
            "leveling": "leveling",
            "tickets-category": "tickets_category",
            "staff-role": "staff_role",
        }
        if action == "overview":
            fields = [
                (key.replace("_", " ").title(), self.database.get_setting(guild_id, key, "No configurado"), False)
                for key in ("language", "theme", "timezone", "log_channel", "welcome_channel", "staff_role")
            ]
            await self._send(interaction, "config", "Configuración del servidor", fields=fields, ephemeral=True)
            return
        if action in setting_actions:
            if not await require_permissions(interaction, manage_guild=True):
                return
            value = values[0]
            if not value:
                raise ValueError("Incluye el valor en el campo opcional `payload`.")
            if action == "theme" and value.lower() not in THEME_COLORS:
                available = ", ".join(f"`{name}`" for name in THEME_COLORS)
                raise ValueError(f"Tema no válido. Elige uno de: {available}.")
            self.database.set_setting(guild_id, setting_actions[action], value[:500])
            await self._send(interaction, "config", "Ajuste guardado", f"**{action}** se actualizó correctamente.", success=True)
            return
        if action == "reset":
            if not await require_permissions(interaction, manage_guild=True):
                return
            with self.database.connection() as conn:
                conn.execute("DELETE FROM guild_settings WHERE guild_id = ?", (guild_id,))
            await self._send(interaction, "config", "Ajustes restablecidos", "Se eliminaron los ajustes guardados.", success=True)
            return
        exported = {
            key: self.database.get_setting(guild_id, key, "")
            for key in ("language", "theme", "timezone", "log_channel", "welcome_channel", "tickets_category", "staff_role")
        }
        content = json.dumps(exported, ensure_ascii=False, indent=2).encode("utf-8")
        await self._send(
            interaction,
            "config",
            "Exportación de configuración",
            "Archivo JSON con ajustes no sensibles.",
            file=discord.File(io.BytesIO(content), filename="lumenguild-settings.json"),
            ephemeral=True,
        )

    async def _economy(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Handle virtual economy actions with no real-money behavior."""

        if not await require_guild(interaction):
            return
        guild_id, user_id = self._guild_id(interaction), interaction.user.id
        values = _parts(payload, 3)
        if action in {"balance", "profile"}:
            wallet = self.economy.get_wallet(guild_id, user_id)
            await self._send(
                interaction,
                "economy",
                "Perfil económico",
                "Economía virtual del servidor; no tiene valor monetario real.",
                fields=[("💵 Cartera", str(wallet.wallet), True), ("🏦 Banco", str(wallet.bank), True), ("✨ Total", str(wallet.total), True)],
                ephemeral=True,
            )
            return
        if action in {"daily", "weekly", "work"}:
            rules = {"daily": (100, 86_400), "weekly": (700, 604_800), "work": (40, 3_600)}
            reward, cooldown = rules[action]
            wallet, remaining = self.economy.claim(guild_id, user_id, action, reward, cooldown)
            if remaining:
                await self._send(
                    interaction,
                    "economy",
                    "Aún no disponible",
                    f"Vuelve en <t:{_timestamp() + remaining}:R>.",
                    ephemeral=True,
                    success=False,
                )
            else:
                await self._send(
                    interaction,
                    "economy",
                    "Recompensa reclamada",
                    f"Recibiste **{reward}** monedas virtuales.",
                    fields=[("Saldo actual", str(wallet.wallet), True)],
                    success=True,
                )
            return
        if action == "crime":
            reward = random.choice((0, 15, 25, 35))
            if reward:
                self.economy.change_wallet(guild_id, user_id, reward)
                message = f"Acción ficticia completada: recibiste **{reward}** monedas virtuales."
                good = True
            else:
                message, good = "No obtuviste monedas esta vez. No hay sanciones ni dinero real involucrado.", False
            await self._send(interaction, "economy", "Resultado de economía", message, success=good)
            return
        if action in {"deposit", "withdraw"}:
            amount = _positive_int(values[0])
            wallet = self.economy.move_to_bank(guild_id, user_id, amount, withdraw=action == "withdraw")
            await self._send(
                interaction,
                "economy",
                "Movimiento completado",
                f"Se movieron **{amount}** monedas virtuales.",
                fields=[("Cartera", str(wallet.wallet), True), ("Banco", str(wallet.bank), True)],
                success=True,
            )
            return
        if action == "transfer":
            recipient_id, amount_raw = values[0], values[1]
            recipient = await self._member_from_id(interaction, recipient_id)
            amount = _positive_int(amount_raw)
            sender, recipient_wallet = self.economy.transfer(guild_id, user_id, recipient.id, amount)
            await self._send(
                interaction,
                "economy",
                "Transferencia completada",
                f"Enviaste **{amount}** monedas virtuales a {recipient.mention}.",
                fields=[("Tu saldo", str(sender.wallet), True), ("Saldo de destino", str(recipient_wallet.wallet), True)],
                success=True,
            )
            return
        if action in {"leaderboard", "rank"}:
            rows = self.economy.leaderboard(guild_id)
            if not rows:
                description = "Aún no hay actividad económica en este servidor."
            else:
                description = "\n".join(f"**{index}.** <@{member_id}> — {total} monedas" for index, (member_id, total) in enumerate(rows, 1))
            await self._send(interaction, "economy", "Ranking económico", description, ephemeral=action == "rank")
            return
        if action == "inventory":
            items = self.economy.inventory(guild_id, user_id)
            description = "\n".join(f"• **{name}** ×{quantity}" for name, quantity in items) or "Inventario vacío."
            await self._send(interaction, "economy", "Inventario", description, ephemeral=True)
            return
        if action == "shop":
            items = self.economy.shop(guild_id)
            description = "\n".join(f"• **{name}** — {price} monedas\n  {description}" for name, price, description in items) or "La tienda está vacía."
            await self._send(interaction, "economy", "Tienda", description)
            return
        if action == "shop-add":
            if not await require_permissions(interaction, manage_guild=True):
                return
            name, price_raw, description = values
            self.economy.add_shop_item(guild_id, name, _positive_int(price_raw), description)
            await self._send(interaction, "economy", "Artículo guardado", f"**{name}** ya está en la tienda.", success=True)
            return
        if action == "buy":
            wallet = self.economy.buy(guild_id, user_id, values[0])
            await self._send(interaction, "economy", "Compra completada", f"Compraste **{values[0]}**.", fields=[("Saldo", str(wallet.wallet), True)], success=True)
            return
        if action == "sell":
            raise ValueError("La venta requiere una política de precios configurada; usa la tienda para compras por ahora.")
        if action == "reset":
            if not await require_permissions(interaction, administrator=True):
                return
            with self.database.connection() as conn:
                conn.execute("DELETE FROM wallets WHERE guild_id = ?", (guild_id,))
                conn.execute("DELETE FROM inventory WHERE guild_id = ?", (guild_id,))
            await self._send(interaction, "economy", "Economía restablecida", "Se reiniciaron saldos e inventarios del servidor.", success=True)
            return
        await self._send(interaction, "economy", "Reglas de economía", "La economía es virtual, local al servidor y no representa dinero real.", ephemeral=True)

    async def _tickets(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Create and manage private support channels."""

        if not await require_guild(interaction):
            return
        guild = interaction.guild
        assert guild is not None
        guild_id = self._guild_id(interaction)
        channel = interaction.channel
        if action == "open":
            existing = self._find_open_ticket(guild_id, interaction.user.id)
            if existing:
                raise ValueError(f"Ya tienes un ticket abierto: <#{existing}>.")
            category_id = self.database.get_setting(guild_id, "tickets_category")
            category = guild.get_channel(int(category_id)) if category_id.isdigit() else None
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
                guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
            }
            staff_role = self.database.get_setting(guild_id, "staff_role")
            if staff_role.isdigit() and (role := guild.get_role(int(staff_role))):
                overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
            ticket_channel = await guild.create_text_channel(
                name=f"ticket-{interaction.user.name}"[:95],
                category=category if isinstance(category, discord.CategoryChannel) else None,
                overwrites=overwrites,
                reason=f"LumenGuild ticket opened by {interaction.user}",
            )
            with self.database.connection() as conn:
                conn.execute(
                    "INSERT INTO tickets(channel_id, guild_id, owner_id, created_at) VALUES (?, ?, ?, ?)",
                    (ticket_channel.id, guild_id, interaction.user.id, _timestamp()),
                )
            await ticket_channel.send(embed=make_embed("tickets", "Ticket abierto", "Explica tu solicitud; el equipo responderá aquí."))
            await self._send(interaction, "tickets", "Ticket creado", f"Tu canal privado: {ticket_channel.mention}", ephemeral=True, success=True)
            return
        if not isinstance(channel, discord.TextChannel):
            raise ValueError("Esta acción necesita un canal de texto.")
        ticket = self._ticket(channel.id)
        if ticket is None:
            raise ValueError("Este canal no es un ticket gestionado por LumenGuild.")
        if action == "close":
            if interaction.user.id != ticket["owner_id"] and not await require_permissions(interaction, manage_channels=True):
                return
            with self.database.connection() as conn:
                conn.execute("UPDATE tickets SET status = 'closed' WHERE channel_id = ?", (channel.id,))
            await self._send(interaction, "tickets", "Ticket cerrado", "El canal se eliminará en unos segundos.", success=True)
            await asyncio.sleep(4)
            await channel.delete(reason="LumenGuild ticket closed")
            return
        if action in {"add", "remove"}:
            if not await require_permissions(interaction, manage_channels=True):
                return
            member = await self._member_from_id(interaction, _parts(payload)[0])
            overwrite = channel.overwrites_for(member)
            overwrite.view_channel = action == "add"
            overwrite.send_messages = action == "add"
            await channel.set_permissions(member, overwrite=overwrite, reason="LumenGuild ticket access update")
            await self._send(interaction, "tickets", "Acceso actualizado", f"{member.mention} fue {'añadido' if action == 'add' else 'retirado'} del ticket.", success=True)
            return
        if action == "rename":
            if not await require_permissions(interaction, manage_channels=True):
                return
            name = _parts(payload)[0]
            if not name:
                raise ValueError("Incluye el nuevo nombre en `payload`.")
            await channel.edit(name=name[:95], reason="LumenGuild ticket renamed")
            await self._send(interaction, "tickets", "Ticket renombrado", f"Nuevo nombre: **{name[:95]}**.", success=True)
            return
        if action == "claim":
            if not await require_permissions(interaction, manage_channels=True):
                return
            with self.database.connection() as conn:
                conn.execute("UPDATE tickets SET claimed_by = ? WHERE channel_id = ?", (interaction.user.id, channel.id))
            await self._send(interaction, "tickets", "Ticket reclamado", f"Atendido por {interaction.user.mention}.", success=True)
            return
        if action == "transcript":
            if not await require_permissions(interaction, manage_channels=True):
                return
            lines: list[str] = []
            async for message in channel.history(limit=200, oldest_first=True):
                lines.append(f"[{message.created_at.isoformat()}] {message.author}: {message.clean_content}")
            data = "\n".join(lines).encode("utf-8")
            await self._send(interaction, "tickets", "Transcript generado", "Se adjuntaron hasta 200 mensajes de texto.", file=discord.File(io.BytesIO(data), filename=f"ticket-{channel.id}.txt"), ephemeral=True)
            return
        await self._send(
            interaction,
            "tickets",
            "Centro de atención",
            "Pulsa el botón para abrir un ticket privado, o usa `/tickets open`.",
            view=TicketPanel(self),
        )

    async def _giveaway(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Operate transparent, local, non-payment giveaways."""

        if not await require_guild(interaction):
            return
        guild_id = self._guild_id(interaction)
        values = _parts(payload, 3)
        if action == "start":
            if not await require_permissions(interaction, manage_guild=True):
                return
            prize, minutes_raw, winners_raw = values
            if not prize:
                raise ValueError("Formato: `premio|minutos|ganadores`.")
            minutes, winners = _positive_int(minutes_raw, maximum=43_200), _positive_int(winners_raw, maximum=25)
            channel = interaction.channel
            if not isinstance(channel, discord.abc.Messageable):
                raise ValueError("No puedo publicar el sorteo en este canal.")
            ends_at = _timestamp() + minutes * 60
            with self.database.connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO giveaways(guild_id, channel_id, prize, winner_count, ends_at, created_by) VALUES (?, ?, ?, ?, ?, ?)",
                    (guild_id, interaction.channel_id, prize[:200], winners, ends_at, interaction.user.id),
                )
                giveaway_id = int(cursor.lastrowid)
            embed = make_embed("giveaway", "¡Nuevo sorteo!", f"**Premio:** {prize}\nUsa `/giveaway join {giveaway_id}` para participar.")
            add_fields(embed, [("Finaliza", f"<t:{ends_at}:R>", True), ("Ganadores", str(winners), True), ("ID", str(giveaway_id), True)])
            message = await channel.send(embed=embed)
            with self.database.connection() as conn:
                conn.execute("UPDATE giveaways SET message_id = ? WHERE giveaway_id = ?", (message.id, giveaway_id))
            await self._send(interaction, "giveaway", "Sorteo iniciado", f"ID **{giveaway_id}** creado correctamente.", ephemeral=True, success=True)
            return
        if action in {"join", "leave"}:
            giveaway_id = _positive_int(values[0])
            giveaway = self._giveaway_record(giveaway_id, guild_id)
            if giveaway is None or giveaway["status"] != "active":
                raise ValueError("No encontré un sorteo activo con ese ID.")
            with self.database.connection() as conn:
                if action == "join":
                    conn.execute("INSERT OR IGNORE INTO giveaway_entries(giveaway_id, user_id) VALUES (?, ?)", (giveaway_id, interaction.user.id))
                else:
                    conn.execute("DELETE FROM giveaway_entries WHERE giveaway_id = ? AND user_id = ?", (giveaway_id, interaction.user.id))
            await self._send(interaction, "giveaway", "Participación actualizada", f"{'Entraste' if action == 'join' else 'Saliste'} del sorteo **{giveaway_id}**.", ephemeral=True, success=True)
            return
        if action in {"end", "reroll"}:
            if not await require_permissions(interaction, manage_guild=True):
                return
            giveaway_id = _positive_int(values[0])
            giveaway = self._giveaway_record(giveaway_id, guild_id)
            if giveaway is None:
                raise ValueError("No encontré ese sorteo.")
            winners = self._draw_winners(giveaway_id, int(giveaway["winner_count"]))
            if action == "end":
                with self.database.connection() as conn:
                    conn.execute("UPDATE giveaways SET status = 'ended' WHERE giveaway_id = ?", (giveaway_id,))
            mentions = ", ".join(f"<@{user_id}>" for user_id in winners) or "Sin participantes válidos"
            await self._send(interaction, "giveaway", "Ganadores seleccionados", f"Sorteo **{giveaway_id}**: {mentions}", success=bool(winners))
            return
        if action in {"pause", "resume"}:
            if not await require_permissions(interaction, manage_guild=True):
                return
            giveaway_id = _positive_int(values[0])
            with self.database.connection() as conn:
                cursor = conn.execute("UPDATE giveaways SET status = ? WHERE giveaway_id = ? AND guild_id = ?", ("paused" if action == "pause" else "active", giveaway_id, guild_id))
            if cursor.rowcount != 1:
                raise ValueError("No encontré ese sorteo en este servidor.")
            await self._send(interaction, "giveaway", "Estado actualizado", f"Sorteo **{giveaway_id}** {'pausado' if action == 'pause' else 'reanudado'}.", success=True)
            return
        if action in {"list", "history", "info", "winners"}:
            with self.database.connection() as conn:
                rows = conn.execute("SELECT giveaway_id, prize, ends_at, status FROM giveaways WHERE guild_id = ? ORDER BY giveaway_id DESC LIMIT 15", (guild_id,)).fetchall()
            description = "\n".join(f"**#{row['giveaway_id']}** · {row['prize']} · {row['status']} · <t:{row['ends_at']}:R>" for row in rows) or "No hay sorteos registrados."
            await self._send(interaction, "giveaway", "Sorteos del servidor", description, ephemeral=action == "info")
            return
        await self._send(interaction, "giveaway", "Gestión de sorteos", "Los sorteos son locales, transparentes y no usan pagos ni datos externos.", ephemeral=True)

    async def _moderation(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Handle permission-checked moderation and persistent audit cases."""

        if not await require_guild(interaction):
            return
        guild = interaction.guild
        assert guild is not None
        guild_id = self._guild_id(interaction)
        values = _parts(payload, 3)
        if action == "warn":
            if not await require_permissions(interaction, moderate_members=True):
                return
            member = await self._member_from_id(interaction, values[0])
            reason = values[1] or "Sin motivo indicado"
            self._case(guild_id, member.id, interaction.user.id, "warn", reason)
            await self._send(interaction, "moderation", "Advertencia registrada", f"{member.mention}: {reason}", success=True)
            return
        if action == "warnings":
            member = await self._member_from_id(interaction, values[0] or str(interaction.user.id))
            with self.database.connection() as conn:
                rows = conn.execute("SELECT case_id, reason, created_at FROM moderation_cases WHERE guild_id = ? AND user_id = ? AND action = 'warn' ORDER BY case_id DESC LIMIT 20", (guild_id, member.id)).fetchall()
            description = "\n".join(f"**#{row['case_id']}** · {row['reason']} · <t:{row['created_at']}:d>" for row in rows) or "Sin advertencias registradas."
            await self._send(interaction, "moderation", f"Advertencias de {member.display_name}", description, ephemeral=True)
            return
        if action == "clear-warnings":
            if not await require_permissions(interaction, moderate_members=True):
                return
            member = await self._member_from_id(interaction, values[0])
            with self.database.connection() as conn:
                conn.execute("DELETE FROM moderation_cases WHERE guild_id = ? AND user_id = ? AND action = 'warn'", (guild_id, member.id))
            await self._send(interaction, "moderation", "Advertencias eliminadas", f"Se limpiaron las advertencias de {member.mention}.", success=True)
            return
        if action in {"kick", "ban", "timeout"}:
            permission = {"kick": "kick_members", "ban": "ban_members", "timeout": "moderate_members"}[action]
            if not await require_permissions(interaction, **{permission: True}):
                return
            member = await self._member_from_id(interaction, values[0])
            actor = interaction.user
            if not isinstance(actor, discord.Member) or not bot_can_manage(actor, member):
                raise ValueError("No puedes actuar sobre este miembro por jerarquía de roles o porque eres el objetivo.")
            reason = values[1] or "Acción de moderación LumenGuild"
            if action == "kick":
                await member.kick(reason=reason)
            elif action == "ban":
                await member.ban(reason=reason, delete_message_days=0)
            else:
                minutes = _positive_int(values[2] or "10", maximum=40_320)
                await member.timeout(timedelta(minutes=minutes), reason=reason)
            self._case(guild_id, member.id, interaction.user.id, action, reason)
            await self._send(interaction, "moderation", "Acción aplicada", f"**{action}** aplicado a {member.mention}.\nMotivo: {reason}", success=True)
            return
        if action == "unban":
            if not await require_permissions(interaction, ban_members=True):
                return
            user_id = _positive_int(values[0], maximum=9_999_999_999_999_999_999)
            user = await self.fetch_user(user_id)
            await guild.unban(user, reason=values[1] or "LumenGuild unban")
            self._case(guild_id, user_id, interaction.user.id, "unban", values[1] or "Sin motivo")
            await self._send(interaction, "moderation", "Baneo revocado", f"{user.mention} puede volver a unirse.", success=True)
            return
        if action == "untimeout":
            if not await require_permissions(interaction, moderate_members=True):
                return
            member = await self._member_from_id(interaction, values[0])
            await member.timeout(None, reason=values[1] or "LumenGuild untimeout")
            self._case(guild_id, member.id, interaction.user.id, "untimeout", values[1] or "Sin motivo")
            await self._send(interaction, "moderation", "Pausa retirada", f"Se retiró la pausa de {member.mention}.", success=True)
            return
        if action == "purge":
            if not await require_permissions(interaction, manage_messages=True):
                return
            channel = interaction.channel
            if not isinstance(channel, discord.TextChannel):
                raise ValueError("La limpieza requiere un canal de texto.")
            count = _positive_int(values[0], maximum=100)
            deleted = await channel.purge(limit=count, reason="LumenGuild purge")
            await self._send(interaction, "moderation", "Mensajes eliminados", f"Se eliminaron **{len(deleted)}** mensajes.", ephemeral=True, success=True)
            return
        if action == "case":
            case_id = _positive_int(values[0])
            with self.database.connection() as conn:
                row = conn.execute("SELECT * FROM moderation_cases WHERE case_id = ? AND guild_id = ?", (case_id, guild_id)).fetchone()
            if row is None:
                raise ValueError("No existe ese caso en este servidor.")
            await self._send(interaction, "moderation", f"Caso #{case_id}", fields=[("Acción", str(row["action"]), True), ("Usuario", f"<@{row['user_id']}>", True), ("Moderador", f"<@{row['moderator_id']}>", True), ("Motivo", str(row["reason"]), False)], ephemeral=True)
            return
        with self.database.connection() as conn:
            rows = conn.execute("SELECT case_id, action, user_id, reason FROM moderation_cases WHERE guild_id = ? ORDER BY case_id DESC LIMIT 15", (guild_id,)).fetchall()
        description = "\n".join(f"**#{row['case_id']}** · {row['action']} · <@{row['user_id']}> · {row['reason']}" for row in rows) or "No hay casos registrados."
        await self._send(interaction, "moderation", "Registro de moderación", description, ephemeral=True)

    async def _admin(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Manage channels and roles with native Discord permission checks."""

        if not await require_guild(interaction):
            return
        guild = interaction.guild
        assert guild is not None
        values = _parts(payload, 3)
        channel = interaction.channel
        if action in {"lock", "unlock"}:
            if not await require_permissions(interaction, manage_channels=True):
                return
            if not isinstance(channel, discord.TextChannel):
                raise ValueError("Esta acción requiere un canal de texto.")
            overwrite = channel.overwrites_for(guild.default_role)
            overwrite.send_messages = action == "unlock"
            await channel.set_permissions(guild.default_role, overwrite=overwrite, reason="LumenGuild channel lock")
            await self._send(interaction, "admin", "Canal actualizado", f"El canal fue {'desbloqueado' if action == 'unlock' else 'bloqueado'}.", success=True)
            return
        if action == "slowmode":
            if not await require_permissions(interaction, manage_channels=True):
                return
            if not isinstance(channel, discord.TextChannel):
                raise ValueError("Esta acción requiere un canal de texto.")
            seconds = int(values[0] or "0")
            if not 0 <= seconds <= 21_600:
                raise ValueError("El modo lento debe estar entre 0 y 21600 segundos.")
            await channel.edit(slowmode_delay=seconds, reason="LumenGuild slowmode")
            await self._send(interaction, "admin", "Modo lento actualizado", f"Retraso: **{seconds}** segundos.", success=True)
            return
        if action == "nickname":
            if not await require_permissions(interaction, manage_nicknames=True):
                return
            member = await self._member_from_id(interaction, values[0])
            await member.edit(nick=values[1][:32] or None, reason="LumenGuild nickname")
            await self._send(interaction, "admin", "Apodo actualizado", f"Se actualizó el apodo de {member.mention}.", success=True)
            return
        if action in {"role-add", "role-remove"}:
            if not await require_permissions(interaction, manage_roles=True):
                return
            member, role = await self._member_from_id(interaction, values[0]), guild.get_role(_positive_int(values[1]))
            if role is None:
                raise ValueError("No encontré ese rol.")
            if role >= guild.me.top_role:
                raise ValueError("El rol objetivo debe estar por debajo del rol del bot.")
            if action == "role-add":
                await member.add_roles(role, reason="LumenGuild role add")
            else:
                await member.remove_roles(role, reason="LumenGuild role remove")
            await self._send(interaction, "admin", "Rol actualizado", f"{role.mention} fue {'añadido a' if action == 'role-add' else 'retirado de'} {member.mention}.", success=True)
            return
        if action == "channel-create":
            if not await require_permissions(interaction, manage_channels=True):
                return
            name = values[0]
            if not name:
                raise ValueError("Incluye el nombre del canal en `payload`.")
            created = await guild.create_text_channel(name=name[:95], reason="LumenGuild channel create")
            await self._send(interaction, "admin", "Canal creado", f"Se creó {created.mention}.", success=True)
            return
        if action == "channel-delete":
            if not await require_permissions(interaction, manage_channels=True):
                return
            target = guild.get_channel(_positive_int(values[0]))
            if target is None:
                raise ValueError("No encontré ese canal.")
            await self._send(interaction, "admin", "Canal marcado para eliminación", f"Se eliminará **{target.name}** en unos segundos.", success=True)
            await asyncio.sleep(4)
            await target.delete(reason="LumenGuild channel delete")
            return
        if action == "announcement":
            if not await require_permissions(interaction, manage_guild=True):
                return
            title, text = values[0] or "Anuncio", values[1] or "Sin contenido"
            if not isinstance(channel, discord.abc.Messageable):
                raise ValueError("No puedo publicar en este canal.")
            await channel.send(embed=make_embed("admin", title[:256], text[:4000]))
            await self._send(interaction, "admin", "Anuncio publicado", "El anuncio visual se envió al canal actual.", ephemeral=True, success=True)
            return
        summary = [
            ("Servidor", guild.name, True),
            ("Canales", str(len(guild.channels)), True),
            ("Roles", str(len(guild.roles)), True),
            ("Miembros", str(guild.member_count or 0), True),
        ]
        await self._send(interaction, "admin", "Resumen administrativo", fields=summary, ephemeral=True)

    async def _productivity(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Handle private task, note, and reminder actions."""

        if not await require_guild(interaction):
            return
        guild_id, user_id = self._guild_id(interaction), interaction.user.id
        values = _parts(payload, 2)
        if action == "task-add":
            task_id = self.productivity.add_task(guild_id, user_id, values[0])
            await self._send(interaction, "productivity", "Tarea añadida", f"Tarea **#{task_id}** guardada de forma privada.", ephemeral=True, success=True)
            return
        if action == "task-list":
            items = self.productivity.tasks(guild_id, user_id)
            description = "\n".join(f"{'✅' if done else '⬜'} **#{task_id}** {content}" for task_id, content, done in items) or "No tienes tareas guardadas."
            await self._send(interaction, "productivity", "Tus tareas", description, ephemeral=True)
            return
        if action == "task-done":
            self.productivity.complete_task(guild_id, user_id, _positive_int(values[0]))
            await self._send(interaction, "productivity", "Tarea completada", "La tarea se marcó como terminada.", ephemeral=True, success=True)
            return
        if action == "task-remove":
            self.productivity.remove_task(guild_id, user_id, _positive_int(values[0]))
            await self._send(interaction, "productivity", "Tarea eliminada", "La tarea se retiró de tu lista.", ephemeral=True, success=True)
            return
        if action == "task-clear":
            count = self.productivity.clear_completed(guild_id, user_id)
            await self._send(interaction, "productivity", "Limpieza completada", f"Se retiraron **{count}** tareas terminadas.", ephemeral=True, success=True)
            return
        if action == "note-add":
            note_id = self.productivity.add_note(guild_id, user_id, values[0])
            await self._send(interaction, "productivity", "Nota guardada", f"Nota **#{note_id}** guardada de forma privada.", ephemeral=True, success=True)
            return
        if action == "note-list":
            items = self.productivity.notes(guild_id, user_id)
            description = "\n".join(f"**#{note_id}** · {content}" for note_id, content in items) or "No tienes notas guardadas."
            await self._send(interaction, "productivity", "Tus notas", description, ephemeral=True)
            return
        if action == "reminder-add":
            reminder_id = self.productivity.add_reminder(guild_id, user_id, _positive_int(values[0], maximum=43_200), values[1])
            await self._send(interaction, "productivity", "Recordatorio creado", f"Recordatorio **#{reminder_id}** guardado; se intentará enviar por mensaje directo.", ephemeral=True, success=True)
            return
        if action == "reminder-list":
            items = self.productivity.reminders(guild_id, user_id)
            description = "\n".join(f"**#{reminder_id}** · <t:{due_at}:R> · {content}" for reminder_id, content, due_at in items) or "No tienes recordatorios pendientes."
            await self._send(interaction, "productivity", "Tus recordatorios", description, ephemeral=True)
            return
        if action == "reminder-remove":
            self.productivity.remove_reminder(guild_id, user_id, _positive_int(values[0]))
            await self._send(interaction, "productivity", "Recordatorio eliminado", "El recordatorio se retiró de tu lista.", ephemeral=True, success=True)
            return
        if action in {"pomodoro", "start-focus"}:
            minutes = _positive_int(values[0] or "25", maximum=240)
            await self._send(interaction, "productivity", "Sesión de foco", f"Empieza con **{minutes} minutos**. Silencia distracciones y termina con `/productivity stop-focus`.", ephemeral=True, success=True)
            return
        await self._send(interaction, "productivity", "Foco finalizado", "Sesión registrada localmente para tu seguimiento personal.", ephemeral=True, success=True)

    async def _utility(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Provide safe server and account information without data scraping."""

        if action == "ping":
            await self._send(interaction, "utility", "Latencia", f"Gateway: **{round(self.latency * 1000)} ms**.", ephemeral=True)
            return
        if action == "avatar":
            embed = make_embed("utility", f"Avatar de {interaction.user.display_name}")
            embed.set_image(url=interaction.user.display_avatar.url)
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        if not await require_guild(interaction):
            return
        guild = interaction.guild
        assert guild is not None
        channel = interaction.channel
        if action == "user-info":
            member = interaction.user
            roles = ", ".join(role.mention for role in getattr(member, "roles", [])[1:]) or "Sin roles"
            await self._send(interaction, "utility", f"Perfil de {member.display_name}", fields=[("ID", str(member.id), True), ("Creación", f"<t:{int(member.created_at.timestamp())}:D>", True), ("Roles", roles[:1000], False)], ephemeral=True)
            return
        if action == "server-info":
            await self._send(interaction, "utility", guild.name, fields=[("ID", str(guild.id), True), ("Miembros", str(guild.member_count or 0), True), ("Canales", str(len(guild.channels)), True), ("Roles", str(len(guild.roles)), True)], ephemeral=True)
            return
        if action == "channel-info":
            name = getattr(channel, "name", "Canal desconocido")
            await self._send(interaction, "utility", f"Canal: {name}", fields=[("ID", str(interaction.channel_id), True), ("Tipo", type(channel).__name__, True)], ephemeral=True)
            return
        if action == "role-info":
            roles = ", ".join(role.mention for role in getattr(interaction.user, "roles", [])[1:]) or "Sin roles adicionales"
            await self._send(interaction, "utility", "Tus roles", roles[:4000], ephemeral=True)
            return
        if action == "bot-info":
            await self._send(interaction, "utility", "LumenGuild", fields=[("Versión", __version__, True), ("Grupos", str(len(RAW_CATALOG)), True), ("Acciones", str(len(CATALOG)), True), ("Creador", "Lumen AI", True)], ephemeral=True)
            return
        if action == "member-count":
            await self._send(interaction, "utility", "Miembros", f"Este servidor tiene **{guild.member_count or 0}** miembros.")
            return
        if action in {"clock", "calendar"}:
            now = datetime.now(UTC)
            await self._send(interaction, "utility", "Hora UTC", f"<t:{int(now.timestamp())}:F>", ephemeral=True)
            return
        if action == "emoji-list":
            description = " ".join(str(emoji) for emoji in guild.emojis[:100]) or "No hay emojis personalizados visibles."
            await self._send(interaction, "utility", "Emojis del servidor", description, ephemeral=True)
            return
        await self._send(interaction, "utility", "Invitaciones", "Solo los moderadores pueden auditar invitaciones; consulta los ajustes del servidor para detalles.", ephemeral=True)

    async def _community(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Implement community interactions with per-guild storage and rate-safe output."""

        if not await require_guild(interaction):
            return
        guild_id = self._guild_id(interaction)
        values = _parts(payload, 3)
        if action == "poll":
            question, first, second = values
            if not question or not first or not second:
                raise ValueError("Formato: `pregunta|opción 1|opción 2`.")
            embed = make_embed("community", "Encuesta", question)
            add_fields(embed, [("1️⃣", first, False), ("2️⃣", second, False)])
            if not isinstance(interaction.channel, discord.abc.Messageable):
                raise ValueError("No puedo publicar en este canal.")
            message = await interaction.channel.send(embed=embed)
            await message.add_reaction("1️⃣")
            await message.add_reaction("2️⃣")
            await self._send(interaction, "community", "Encuesta publicada", "Vota mediante las reacciones del mensaje.", ephemeral=True, success=True)
            return
        if action in {"suggestion", "feedback"}:
            text = values[0]
            if not text:
                raise ValueError("Escribe el contenido en `payload`.")
            await self._send(interaction, "community", "Gracias por tu aporte", text[:1000], success=True)
            return
        if action == "rep":
            recipient = await self._member_from_id(interaction, values[0])
            if recipient.id == interaction.user.id:
                raise ValueError("No puedes darte reputación a ti mismo.")
            with self.database.connection() as conn:
                conn.execute("INSERT OR IGNORE INTO reputation(guild_id, user_id) VALUES (?, ?)", (guild_id, recipient.id))
                conn.execute("UPDATE reputation SET points = points + 1 WHERE guild_id = ? AND user_id = ?", (guild_id, recipient.id))
            await self._send(interaction, "community", "Reputación otorgada", f"{recipient.mention} recibió un punto de reputación.", success=True)
            return
        if action in {"rep-leaderboard", "leaderboard"}:
            with self.database.connection() as conn:
                rows = conn.execute("SELECT user_id, points FROM reputation WHERE guild_id = ? ORDER BY points DESC LIMIT 10", (guild_id,)).fetchall()
            description = "\n".join(f"**{index}.** <@{row['user_id']}> — {row['points']} puntos" for index, row in enumerate(rows, 1)) or "Aún no hay puntos de reputación."
            await self._send(interaction, "community", "Ranking de reputación", description)
            return
        if action == "afk":
            reason = values[0] or "AFK"
            with self.database.connection() as conn:
                conn.execute("INSERT INTO afk_status(guild_id, user_id, reason) VALUES (?, ?, ?) ON CONFLICT(guild_id, user_id) DO UPDATE SET reason = excluded.reason", (guild_id, interaction.user.id, reason[:300]))
            await self._send(interaction, "community", "Estado AFK activado", reason, ephemeral=True, success=True)
            return
        if action == "afk-clear":
            with self.database.connection() as conn:
                conn.execute("DELETE FROM afk_status WHERE guild_id = ? AND user_id = ?", (guild_id, interaction.user.id))
            await self._send(interaction, "community", "Estado AFK retirado", "Bienvenido de vuelta.", ephemeral=True, success=True)
            return
        if action == "rules":
            rules = self.database.get_setting(guild_id, "rules", "No hay reglas configuradas todavía.")
            await self._send(interaction, "community", "Reglas del servidor", rules)
            return
        if action == "announce":
            if not await require_permissions(interaction, manage_guild=True):
                return
            await self._send(interaction, "community", "Anuncio comunitario", values[0] or "Sin contenido")
            return
        await self._send(interaction, "community", "Comunidad", "Esta acción está disponible como una guía visual y no recopila mensajes privados.", ephemeral=True)

    async def _fun(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Offer lightweight entertainment without unsafe or external content."""

        values = _parts(payload, 3)
        outcomes: dict[str, tuple[str, str]] = {
            "8ball": ("Bola 8", random.choice(("Sí, con calma.", "No por ahora.", "Pregunta de nuevo más tarde.", "Las señales apuntan a que sí."))),
            "coinflip": ("Moneda", random.choice(("🪙 Cara", "🪙 Cruz"))),
            "compliment": ("Cumplido", random.choice(("Tu curiosidad es una fortaleza.", "Aportas valor a la comunidad.", "Tu constancia cuenta."))),
            "joke": ("Chiste", "¿Por qué el programa fue al médico? Porque tenía demasiados bugs."),
            "quote": ("Frase", "Construye con intención, aprende con humildad."),
            "ship": ("Compatibilidad", f"Resultado lúdico: **{random.randint(1, 100)}%**"),
            "guess": ("Adivinanza", "Tengo teclas pero no puertas. ¿Qué soy? Un teclado."),
            "trivia": ("Trivia", "¿Qué significa HTTP? Hypertext Transfer Protocol."),
            "hangman": ("Ahorcado", "Palabra de ejemplo: `_ _ _ _ _ _` · Pista: seguridad defensiva."),
            "would-you-rather": ("¿Qué prefieres?", "¿Documentar primero o depurar primero? Ambas opciones enseñan algo."),
        }
        if action == "dice":
            sides = _positive_int(values[0] or "6", maximum=1000)
            title, description = "Dados", f"🎲 Resultado: **{random.randint(1, sides)}** de d{sides}."
        elif action == "choose":
            options = [option.strip() for option in (payload or "").split("|") if option.strip()]
            if len(options) < 2:
                raise ValueError("Incluye al menos dos opciones separadas por `|`.")
            title, description = "Elección", f"Elijo: **{random.choice(options)}**."
        elif action == "rps":
            pick = values[0].lower()
            if pick not in {"piedra", "papel", "tijeras"}:
                raise ValueError("Elige `piedra`, `papel` o `tijeras` en `payload`.")
            bot_pick = random.choice(("piedra", "papel", "tijeras"))
            title, description = "Piedra, papel o tijeras", f"Elegiste **{pick}**; yo elegí **{bot_pick}**."
        else:
            title, description = outcomes.get(action, ("Diversión", "Actividad disponible."))
        await self._send(interaction, "fun", title, description)

    async def _developer(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Provide local developer utilities and educational guidance."""

        text = _parts(payload)[0]
        if action == "hash":
            if not text:
                raise ValueError("Incluye el texto a resumir en `payload`.")
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            await self._send(interaction, "developer", "SHA-256", f"`{digest}`", ephemeral=True)
            return
        if action == "uuid":
            await self._send(interaction, "developer", "UUID generado", f"`{uuid.uuid4()}`", ephemeral=True)
            return
        if action in {"base64-encode", "base64-decode"}:
            if not text:
                raise ValueError("Incluye el texto en `payload`.")
            if action == "base64-encode":
                result = base64.b64encode(text.encode("utf-8")).decode("ascii")
            else:
                result = base64.b64decode(text.encode("ascii"), validate=True).decode("utf-8", errors="replace")
            await self._send(interaction, "developer", "Resultado Base64", f"```\n{result[:1800]}\n```", ephemeral=True)
            return
        if action == "json-format":
            if not text:
                raise ValueError("Incluye JSON en `payload`.")
            formatted = json.dumps(json.loads(text), ensure_ascii=False, indent=2)
            await self._send(interaction, "developer", "JSON formateado", f"```json\n{formatted[:1800]}\n```", ephemeral=True)
            return
        if action == "json-minify":
            if not text:
                raise ValueError("Incluye JSON en `payload`.")
            compact = json.dumps(json.loads(text), ensure_ascii=False, separators=(",", ":"))
            await self._send(interaction, "developer", "JSON minificado", f"```json\n{compact[:1800]}\n```", ephemeral=True)
            return
        if action == "json-validate":
            if not text:
                raise ValueError("Incluye JSON en `payload`.")
            json.loads(text)
            await self._send(interaction, "developer", "JSON válido", "El contenido se analizó correctamente de forma local.", ephemeral=True, success=True)
            return
        guidance = {
            "regex-test": "Prueba patrones con entradas pequeñas, usa límites de tiempo y evita expresiones con retroceso catastrófico.",
            "semver": "SemVer usa `MAJOR.MINOR.PATCH`: rompe compatibilidad, añade funcionalidad compatible y corrige errores.",
            "code-stats": "Mide complejidad, cobertura, tamaño de cambios y tiempo de revisión; no uses una sola métrica para juzgar calidad.",
            "markdown-preview": "Markdown básico: `# Título`, `**énfasis**`, `` `código` ``, listas y enlaces descriptivos.",
            "cron-explain": "En esta guía, cron utiliza seis campos: segundos, minutos, horas, día del mes, mes y día de semana.",
            "env-check": "Versiona `.env.example`, ignora `.env`, rota secretos expuestos y limita el acceso al entorno de producción.",
            "unicode": "Unicode permite representar texto global; normaliza entradas cuando compares identificadores sensibles.",
        }
        await self._send(interaction, "developer", action.replace("-", " ").title(), guidance.get(action, "Utilidad de desarrollo disponible."), ephemeral=True)

    async def _security(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Give defensive education without scanning, exploitation, or data collection."""

        text = _parts(payload)[0]
        if action == "password-check":
            if not text:
                raise ValueError("Escribe una contraseña de prueba en `payload`; no se guarda ni se registra.")
            score = sum((len(text) >= 14, any(char.islower() for char in text), any(char.isupper() for char in text), any(char.isdigit() for char in text), any(not char.isalnum() for char in text)))
            label = ("Débil", "Básica", "Aceptable", "Fuerte", "Muy fuerte", "Muy fuerte")[score]
            await self._send(interaction, "security", "Evaluación local de contraseña", f"Resultado: **{label}** ({score}/5). Usa frases largas y un gestor de contraseñas.", ephemeral=True)
            return
        if action == "hash-text":
            if not text:
                raise ValueError("Incluye texto de prueba en `payload`.")
            await self._send(interaction, "security", "Huella SHA-256", f"`{hashlib.sha256(text.encode()).hexdigest()}`", ephemeral=True)
            return
        templates = {
            "url-check": "Revisa el dominio real, el esquema HTTPS, errores tipográficos, redirecciones inesperadas y contexto antes de abrir una URL.",
            "phishing-check": "No entregues credenciales; confirma solicitudes por un canal independiente; revisa el dominio y reporta el mensaje sospechoso.",
            "permissions-check": "Solicita solo permisos necesarios, revisa roles elevados periódicamente y separa cuentas administrativas.",
            "secret-check": "Usa `.gitignore`, detectores de secretos, rotación inmediata y variables de entorno. Nunca pegues tokens en chats o commits.",
            "security-headers": "Empieza con CSP, HSTS, X-Content-Type-Options, Referrer-Policy y frame-ancestors; pruébalas antes de imponerlas.",
            "domain-guide": "Evalúa antigüedad, reputación, coincidencia exacta de dominio y si la organización publica un canal oficial de verificación.",
            "incident-template": "1. Detectar y preservar evidencia. 2. Contener. 3. Erradicar. 4. Recuperar. 5. Documentar lecciones y controles.",
            "report-template": "Incluye resumen, impacto, pasos reproducibles no destructivos, evidencia mínima, fecha y contacto seguro.",
            "policy-template": "Define alcance, responsables, clasificación de datos, respuesta a incidentes, revisiones de acceso y ciclo de actualización.",
            "checklist": "Actualiza dependencias, usa MFA, aplica mínimo privilegio, respalda datos, monitoriza eventos y practica recuperación.",
            "safe-link": "Pasa el cursor, confirma el dominio, evita iniciar sesión desde enlaces no solicitados y abre servicios críticos desde marcadores propios.",
            "threat-level": "Informativo: observar. Bajo: corregir planificado. Medio: priorizar. Alto: contener pronto. Crítico: respuesta inmediata coordinada.",
        }
        await self._send(interaction, "security", action.replace("-", " ").title(), templates.get(action, "Guía defensiva disponible."), ephemeral=True)

    async def _help(self, interaction: discord.Interaction, action: str, payload: str | None) -> None:
        """Explain categories, capabilities, privacy, and project identity."""

        if action == "home":
            categories = ", ".join(f"`/{category}`" for category in RAW_CATALOG)
            await self._send(interaction, "help", "LumenGuild", f"Explora: {categories}", ephemeral=True)
            return
        if action == "category":
            category = _parts(payload)[0].lower()
            actions = RAW_CATALOG.get(category)
            if actions is None:
                raise ValueError("Indica una categoría válida, por ejemplo `economy` o `tickets`.")
            description = "\n".join(f"• `/{category} {name}` — {detail}" for name, detail in actions)
            await self._send(interaction, "help", f"Ayuda: /{category}", description[:4000], ephemeral=True)
            return
        if action == "command":
            category, command = _parts(payload, 2)
            actions = dict(RAW_CATALOG.get(category.lower(), ()))
            if command not in actions:
                raise ValueError("Formato: `categoria|accion`, por ejemplo `economy|balance`.")
            await self._send(interaction, "help", f"/{category} {command}", actions[command], ephemeral=True)
            return
        if action == "about":
            await self._send(interaction, "help", "Acerca de LumenGuild", f"Bot abierto multipropósito con **{len(CATALOG)}** acciones slash.\n\nCreado por **Lumen AI** · GitHub **@villatorofidel6-alt** · Discord **px1j**.", ephemeral=True)
            return
        if action == "privacy":
            await self._send(interaction, "help", "Privacidad y seguridad", "LumenGuild almacena solo los datos necesarios para las funciones activadas por cada servidor. No usa self-bots, no recopila tokens y no lee contenido de mensajes para sus comandos slash.", ephemeral=True)
            return
        await self._send(interaction, "help", "Instalación", "Crea una aplicación de Discord, añade el token a `.env`, habilita los permisos necesarios y usa los alcances `bot` y `applications.commands` al invitarla.", ephemeral=True)

    async def _member_from_id(self, interaction: discord.Interaction, raw_id: str) -> discord.Member:
        """Resolve a guild member from an explicitly supplied numeric id."""

        if not await require_guild(interaction):
            raise ValueError("Este comando requiere un servidor.")
        member_id = _positive_int(raw_id, maximum=9_999_999_999_999_999_999)
        guild = interaction.guild
        assert guild is not None
        member = guild.get_member(member_id)
        if member is None:
            try:
                member = await guild.fetch_member(member_id)
            except discord.NotFound as error:
                raise ValueError("No encontré ese miembro en este servidor.") from error
        return member

    def _case(self, guild_id: int, user_id: int, moderator_id: int, action: str, reason: str) -> int:
        """Record one moderation event and return its local case id."""

        with self.database.connection() as conn:
            cursor = conn.execute("INSERT INTO moderation_cases(guild_id, user_id, moderator_id, action, reason, created_at) VALUES (?, ?, ?, ?, ?, ?)", (guild_id, user_id, moderator_id, action, reason[:500], _timestamp()))
        return int(cursor.lastrowid)

    def _ticket(self, channel_id: int) -> Any | None:
        """Read a ticket record by Discord channel id."""

        with self.database.connection() as conn:
            return conn.execute("SELECT * FROM tickets WHERE channel_id = ?", (channel_id,)).fetchone()

    def _find_open_ticket(self, guild_id: int, user_id: int) -> int | None:
        """Return the existing open ticket channel for one user, if any."""

        with self.database.connection() as conn:
            row = conn.execute("SELECT channel_id FROM tickets WHERE guild_id = ? AND owner_id = ? AND status = 'open'", (guild_id, user_id)).fetchone()
        return None if row is None else int(row["channel_id"])

    def _giveaway_record(self, giveaway_id: int, guild_id: int) -> Any | None:
        """Return a giveaway only when it belongs to the current guild."""

        with self.database.connection() as conn:
            return conn.execute("SELECT * FROM giveaways WHERE giveaway_id = ? AND guild_id = ?", (giveaway_id, guild_id)).fetchone()

    def _draw_winners(self, giveaway_id: int, count: int) -> list[int]:
        """Choose unique winners using cryptographically secure randomness."""

        with self.database.connection() as conn:
            rows = conn.execute("SELECT user_id FROM giveaway_entries WHERE giveaway_id = ?", (giveaway_id,)).fetchall()
        participant_ids = [int(row["user_id"]) for row in rows]
        return secrets.SystemRandom().sample(participant_ids, min(count, len(participant_ids)))


class TicketPanel(discord.ui.View):
    """Persistent visual entry point for the private ticket workflow."""

    def __init__(self, bot: LumenGuildBot) -> None:
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(
        label="Abrir ticket",
        style=discord.ButtonStyle.primary,
        emoji="🎫",
        custom_id="lumenguild:ticket-open",
    )
    async def open_ticket(
        self, interaction: discord.Interaction, _: discord.ui.Button[TicketPanel]
    ) -> None:
        """Open a private support ticket through the same guarded service as the slash command."""

        try:
            await self.bot._tickets(interaction, "open", None)
        except (ValueError, EconomyError, ProductivityError) as error:
            await self.bot._error(interaction, str(error))
        except discord.HTTPException:
            LOGGER.exception("Discord API error while opening a ticket from the panel")
            await self.bot._error(interaction, "Discord no pudo abrir el ticket en este momento.")


def run() -> None:
    """Configure logging and launch LumenGuild."""

    settings = Settings.from_environment()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    bot = LumenGuildBot(settings)
    bot.run(settings.token, log_handler=None)
