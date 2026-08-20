# LumenGuild

> **A visual, open-source multipurpose Discord bot with 169 slash-command actions.**

**LumenGuild** is a modular Discord bot for communities that want administration, moderation, tickets, virtual economy, giveaways, productivity, developer utilities, defensive-security guidance, and entertainment in one maintainable project. It is built around Discord application commands and uses visual embeds, purposeful emojis, category colors, ephemeral responses for private workflows, and a small persistent ticket panel.

| Project detail | Value |
|---|---|
| **Language** | Python 3.11+ |
| **Library** | `discord.py` 2.x |
| **Command interface** | Slash-command groups with **169 actions** |
| **Storage** | SQLite by default; no additional infrastructure required |
| **License** | MIT |
| **Project language** | Spanish-first with English documentation |
| **Creator** | Lumen AI · GitHub [@villatorofidel6-alt](https://github.com/villatorofidel6-alt) · Discord `px1j` |

## Español

LumenGuild se diseñó como una base de código abierta y extensible, no como un bot cerrado. Cada categoría tiene un grupo de comandos y delega la lógica a servicios pequeños de persistencia, permisos y presentación. Los comandos de aplicación son la interfaz principal: no hace falta activar lectura de contenido de mensajes para usar los slash commands normales.

> Discord permite organizar comandos de aplicación mediante subcomandos y grupos. LumenGuild expone sus 169 acciones como rutas claras, por ejemplo `/economy balance`, `/tickets open` o `/security phishing-check`.[1]

### Capacidades principales

| Categoría | Ejemplos de acciones | Enfoque visual y funcional |
|---|---|---|
| **Administración** | Canales, roles, anuncios, modo lento y bloqueos. | Embeds naranja y controles sujetos a permisos nativos. |
| **Moderación** | Advertencias, expulsiones, baneos, pausas, limpieza y casos. | Embeds rojos con motivos, registros locales y comprobación de jerarquía. |
| **Tickets** | Apertura privada, asignación, participantes, transcript y panel. | Embed azul y botón persistente `🎫 Abrir ticket`. |
| **Giveaways** | Inicio, participación, pausa, reanudación, cierre y selección. | Embeds rosa con IDs, plazos y selección aleatoria segura. |
| **Economía virtual** | Saldo, daily, weekly, work, banco, tienda, inventario y ranking. | Embeds dorados; sin pagos, apuestas ni dinero real. |
| **Productividad** | Tareas, notas, recordatorios y sesiones de foco. | Respuestas privadas en verde para no llenar el canal. |
| **Comunidad y diversión** | Encuestas, reputación, AFK, trivia, dados, moneda y elecciones. | Embeds morados y rosados con emojis de contexto. |
| **Desarrollo** | JSON, Base64, SHA-256, UUID, SemVer, Markdown y cron. | Herramientas locales y explicaciones claras. |
| **Seguridad defensiva** | Checklists anti-phishing, secretos, permisos, hashes y plantillas de incidentes. | Sin escaneo ofensivo, explotación, self-bot ni recolección de tokens. |

El catálogo completo de las **169 acciones** y sus formatos de entrada se encuentra en [docs/COMMANDS.md](docs/COMMANDS.md). La arquitectura y los límites de seguridad están documentados en [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Instalación rápida

Primero crea una aplicación y un usuario bot en el [Discord Developer Portal](https://discord.com/developers/applications). Para instalar comandos de aplicación junto al bot, la invitación debe incluir los alcances `bot` y `applications.commands`.[1][2] Como LumenGuild consulta miembros concretos para funciones de moderación, roles y tickets, habilita **Guild Members Intent** en la sección de intents privilegiados del portal; Discord exige habilitar esos intents tanto en la configuración de la aplicación como en el código.[3][4]

```bash
git clone https://github.com/villatorofidel6-alt/lumen-guild.git
cd lumen-guild
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

Edita `.env` y asigna tu token únicamente en `DISCORD_TOKEN`. **Nunca** publiques el token, `.env` ni una base de datos con datos de una comunidad. Después inicia el proceso:

```bash
lumenguild
```

Para iterar en un servidor de prueba, define `DISCORD_DEV_GUILD_ID` con el ID de ese servidor antes de ejecutar el bot. El proyecto sincronizará los grupos de comandos con ese servidor de desarrollo. Consulta [docs/INSTALLATION.md](docs/INSTALLATION.md) para el proceso completo, permisos mínimos y solución de problemas.

### Formato de entrada de acciones

Para mantener el catálogo fácil de extender, muchas acciones aceptan un único campo opcional llamado `payload`. Cuando una acción necesita varios valores, sepáralos con `|`. Por ejemplo:

| Acción | Ejemplo de `payload` |
|---|---|
| `/economy transfer` | `123456789012345678|250` |
| `/economy shop-add` | `Badge|125|Insignia virtual` |
| `/giveaway start` | `Teclado mecánico|60|1` |
| `/moderation warn` | `123456789012345678|Incumplimiento de reglas` |
| `/community poll` | `¿Qué canal creamos?|Recursos|Proyectos` |

Los IDs de miembros, roles y canales se introducen deliberadamente de forma explícita. Esto reduce acciones ambiguas, facilita las auditorías y conserva comprobaciones de permisos antes de aplicar cambios.

### Calidad y contribución

El proyecto ejecuta análisis estático con Ruff y pruebas con Pytest en cada pull request mediante GitHub Actions. Ejecuta lo mismo en tu copia antes de abrir una contribución:

```bash
ruff check src tests
pytest -q
```

Las contribuciones deben conservar la separación entre comandos, servicios y la capa visual. Añade una prueba al ampliar economía, persistencia, permisos o el catálogo. Revisa [CONTRIBUTING.md](CONTRIBUTING.md) y [SECURITY.md](SECURITY.md) antes de enviar cambios.

### Uso responsable

LumenGuild está orientado a comunidades autorizadas. No incorpora self-bots, spam, captación de tokens, evasión de controles, ejecución remota, escaneo ofensivo ni automatización sobre cuentas de usuario. La economía es exclusivamente virtual y no representa pagos, premios monetarios ni una plataforma de apuestas.

## English

LumenGuild is an open, extensible foundation rather than a closed bot. Every category is a command group that delegates work to small storage, permission, and presentation services. Application commands are the primary interface, so ordinary slash-command operation does not require message-content access.

The bot ships with **169 slash-command actions** across administration, moderation, tickets, giveaways, virtual economy, productivity, community, fun, developer utilities, and defensive security. Its embeds use category-specific colors and purposeful emojis, while sensitive workflows default to ephemeral responses.

### Quick start

Create a Discord application and bot user, install it with the `bot` and `applications.commands` scopes, enable **Guild Members Intent**, then clone this repository and configure `DISCORD_TOKEN` in a private `.env` file. Run `lumenguild` to start the gateway process. The [installation guide](docs/INSTALLATION.md) provides the complete bilingual setup flow.

The SQLite database is created automatically and is intentionally excluded from version control. Each persisted record is scoped to a Discord guild, which prevents economy, ticket, task, giveaway, and configuration records from being shared across communities.

## Credits

LumenGuild is created under the **Lumen AI** brand by GitHub [@villatorofidel6-alt](https://github.com/villatorofidel6-alt). Discord contact: `px1j`.

## License

This project is available under the [MIT License](LICENSE).

## References

[1]: https://docs.discord.com/developers/interactions/application-commands "Discord Developer Documentation: Application Commands"
[2]: https://docs.discord.com/developers/topics/oauth2 "Discord Developer Documentation: OAuth2"
[3]: https://docs.discord.com/developers/events/gateway "Discord Developer Documentation: Gateway and Intents"
[4]: https://discordpy.readthedocs.io/en/latest/intents.html "discord.py Documentation: A Primer to Gateway Intents"
