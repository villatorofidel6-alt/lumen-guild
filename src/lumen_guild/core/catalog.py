"""Single source of truth for the public slash-action catalogue."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ActionSpec:
    """One documented action exposed beneath a Discord application-command group."""

    category: str
    action: str
    description_es: str
    admin_only: bool = False


RAW_CATALOG: dict[str, tuple[tuple[str, str], ...]] = {
    "config": (("overview", "Muestra la configuración actual"), ("language", "Cambia el idioma"), ("theme", "Cambia el tema visual"), ("timezone", "Define la zona horaria"), ("log-channel", "Define el canal de registros"), ("mod-log-channel", "Define el canal de moderación"), ("welcome-channel", "Define el canal de bienvenida"), ("welcome-message", "Guarda el mensaje de bienvenida"), ("leveling", "Activa o desactiva niveles"), ("tickets-category", "Define la categoría de tickets"), ("staff-role", "Define el rol de atención"), ("reset", "Restablece ajustes"), ("export", "Resume ajustes exportables")),
    "admin": (("server", "Resume administración"), ("lock", "Bloquea el canal"), ("unlock", "Desbloquea el canal"), ("slowmode", "Configura modo lento"), ("nickname", "Cambia un apodo"), ("role-add", "Añade un rol"), ("role-remove", "Retira un rol"), ("channel-create", "Crea un canal"), ("channel-delete", "Elimina un canal"), ("announcement", "Publica un anuncio"), ("backup-create", "Guarda estructura"), ("backup-list", "Lista respaldos"), ("invite-settings", "Revisa invitaciones"), ("automod-status", "Muestra estado de AutoMod")),
    "moderation": (("warn", "Registra una advertencia"), ("warnings", "Lista advertencias"), ("clear-warnings", "Limpia advertencias"), ("kick", "Expulsa un miembro"), ("ban", "Banea un miembro"), ("unban", "Revoca un baneo"), ("timeout", "Aplica una pausa"), ("untimeout", "Quita una pausa"), ("purge", "Elimina mensajes"), ("case", "Consulta un caso"), ("notes", "Gestiona notas de staff"), ("modlog", "Muestra registros")),
    "tickets": (("open", "Abre un ticket privado"), ("close", "Cierra el ticket actual"), ("add", "Añade un participante"), ("remove", "Retira un participante"), ("rename", "Renombra el ticket"), ("claim", "Reclama un ticket"), ("transcript", "Genera un transcript"), ("panel", "Publica el panel")),
    "giveaway": (("start", "Inicia un sorteo"), ("end", "Finaliza un sorteo"), ("reroll", "Repite ganadores"), ("pause", "Pausa un sorteo"), ("resume", "Reanuda un sorteo"), ("list", "Lista sorteos"), ("info", "Muestra datos"), ("join", "Entra al sorteo"), ("leave", "Sale del sorteo"), ("settings", "Muestra reglas"), ("create-channel", "Crea canal de sorteos"), ("blacklist-add", "Restringe un usuario"), ("blacklist-remove", "Quita restricción"), ("blacklist-list", "Lista restricciones"), ("winners", "Muestra ganadores"), ("history", "Muestra historial"), ("announce", "Publica un aviso"), ("clear", "Limpia sorteos cerrados")),
    "economy": (("balance", "Consulta tu saldo"), ("daily", "Reclama recompensa diaria"), ("weekly", "Reclama recompensa semanal"), ("work", "Trabaja por monedas"), ("crime", "Acción ficticia de riesgo"), ("deposit", "Deposita monedas"), ("withdraw", "Retira monedas"), ("transfer", "Transfiere monedas"), ("leaderboard", "Muestra el ranking"), ("inventory", "Muestra inventario"), ("shop", "Muestra la tienda"), ("shop-add", "Añade artículo"), ("buy", "Compra un artículo"), ("sell", "Vende un artículo"), ("profile", "Muestra perfil económico"), ("rank", "Muestra tu posición"), ("settings", "Muestra reglas"), ("reset", "Restablece economía")),
    "utility": (("ping", "Mide latencia"), ("avatar", "Muestra tu avatar"), ("user-info", "Muestra tu información"), ("server-info", "Muestra información del servidor"), ("channel-info", "Muestra información del canal"), ("role-info", "Lista tus roles"), ("bot-info", "Muestra estado del bot"), ("member-count", "Muestra miembros"), ("clock", "Muestra la hora"), ("calendar", "Muestra la fecha"), ("invite-info", "Resume invitaciones"), ("emoji-list", "Resume emojis")),
    "productivity": (("task-add", "Añade una tarea"), ("task-list", "Lista tus tareas"), ("task-done", "Completa una tarea"), ("task-remove", "Elimina una tarea"), ("task-clear", "Limpia tareas hechas"), ("reminder-add", "Crea un recordatorio"), ("reminder-list", "Lista recordatorios"), ("reminder-remove", "Elimina un recordatorio"), ("pomodoro", "Inicia un pomodoro"), ("start-focus", "Inicia foco manual"), ("stop-focus", "Finaliza foco manual"), ("note-add", "Añade una nota"), ("note-list", "Lista tus notas")),
    "community": (("poll", "Publica una encuesta"), ("close-poll", "Cierra una encuesta"), ("suggestion", "Envía una sugerencia"), ("feedback", "Envía feedback"), ("level", "Muestra nivel"), ("leaderboard", "Muestra ranking"), ("profile", "Muestra perfil"), ("rep", "Da reputación"), ("rep-leaderboard", "Ranking de reputación"), ("announce", "Publica un aviso"), ("afk", "Marca estado AFK"), ("afk-clear", "Quita estado AFK"), ("welcome-preview", "Previsualiza bienvenida"), ("rules", "Muestra reglas")),
    "fun": (("8ball", "Responde una pregunta"), ("coinflip", "Lanza una moneda"), ("dice", "Lanza dados"), ("choose", "Elige una opción"), ("compliment", "Genera un cumplido"), ("joke", "Muestra un chiste"), ("quote", "Muestra una frase"), ("ship", "Genera compatibilidad"), ("rps", "Juega piedra papel tijeras"), ("guess", "Inicia una adivinanza"), ("trivia", "Muestra trivia"), ("hangman", "Inicia ahorcado"), ("would-you-rather", "Muestra una elección")),
    "developer": (("json-format", "Guía de formato JSON"), ("json-minify", "Guía de minificación JSON"), ("json-validate", "Guía de validación JSON"), ("hash", "Genera hash SHA-256"), ("base64-encode", "Guía Base64"), ("base64-decode", "Guía Base64 inversa"), ("uuid", "Genera UUID"), ("regex-test", "Guía de regex"), ("semver", "Explica SemVer"), ("code-stats", "Muestra métricas de código"), ("markdown-preview", "Muestra Markdown"), ("cron-explain", "Explica cron"), ("env-check", "Revisa prácticas .env"), ("unicode", "Muestra Unicode")),
    "security": (("password-check", "Evalúa una contraseña localmente"), ("url-check", "Guía de revisión URL"), ("phishing-check", "Checklist antiphishing"), ("permissions-check", "Guía de permisos"), ("secret-check", "Checklist de secretos"), ("hash-text", "Explica hashes"), ("security-headers", "Muestra cabeceras web"), ("domain-guide", "Guía de dominios"), ("incident-template", "Plantilla de incidentes"), ("report-template", "Plantilla de reporte"), ("policy-template", "Plantilla de política"), ("checklist", "Checklist de endurecimiento"), ("safe-link", "Guía de enlaces seguros"), ("threat-level", "Explica severidad")),
    "help": (("home", "Muestra categorías"), ("category", "Describe una categoría"), ("command", "Describe una acción"), ("about", "Muestra el proyecto"), ("privacy", "Muestra privacidad"), ("invite", "Explica invitación")),
}

ADMIN_CATEGORIES = {"config", "admin", "moderation"}


def build_catalog() -> tuple[ActionSpec, ...]:
    """Build the complete immutable action catalogue."""

    return tuple(
        ActionSpec(category, action, description, category in ADMIN_CATEGORIES)
        for category, actions in RAW_CATALOG.items()
        for action, description in actions
    )


CATALOG = build_catalog()


def actions_for(category: str) -> tuple[ActionSpec, ...]:
    """Return actions belonging to one public command group."""

    return tuple(spec for spec in CATALOG if spec.category == category)
