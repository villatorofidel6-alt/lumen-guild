# Arquitectura de LumenGuild / LumenGuild Architecture

LumenGuild es un bot multipropósito para Discord construido con Python 3.11+, `discord.py` y SQLite. El proyecto usa comandos de aplicación agrupados: cada categoría visible, como `/economy` o `/tickets`, es un grupo y sus acciones se exponen como subcomandos. Esta estructura mantiene una experiencia navegable aun cuando la aplicación contiene un catálogo amplio de acciones. Discord permite organizar los comandos de aplicación mediante subcomandos y grupos de subcomandos; los comandos de prueba pueden registrarse por servidor y los globales se publican cuando están listos.[1]

LumenGuild is a multipurpose Discord bot built with Python 3.11+, `discord.py`, and SQLite. The project uses grouped application commands: each visible category, such as `/economy` or `/tickets`, is a group and its actions are exposed as subcommands. This keeps the experience navigable even with a broad action catalogue. Discord supports organizing application commands with subcommands and subcommand groups; guild-scoped commands are suitable for rapid testing, while global commands are intended for public use.[1]

## Principios de diseño / Design principles

| Principio / Principle | Aplicación / Application |
|---|---|
| **Slash-first** | La interfaz primaria utiliza comandos de aplicación; no requiere leer el contenido de mensajes para operar. / The primary interface uses application commands; it does not require message-content access for normal operation. |
| **Módulos aislados** | Cada categoría vive en un módulo y comparte solo servicios tipados de persistencia, presentación y permisos. / Each category lives in a module and shares only typed storage, presentation, and permission services. |
| **Embeds consistentes** | Respuestas con color, icono, título, pie y campos según la categoría. / Responses use category-specific color, icon, title, footer, and fields. |
| **Menor privilegio** | Los comandos sensibles comprueban permisos de Discord y validan el contexto antes de cambiar miembros, canales o roles. / Sensitive commands check Discord permissions and validate context before changing members, channels, or roles. |
| **Datos por servidor** | Economía, tareas, tickets, sorteos, avisos y ajustes se separan por `guild_id`. / Economy, tasks, tickets, giveaways, warnings, and settings are separated by `guild_id`. |
| **Código extensible** | El catálogo declara metadatos, permisos y manejadores, facilitando añadir nuevas acciones sin duplicar la capa visual. / The catalogue declares metadata, permissions, and handlers, making new actions easy to add without duplicating the visual layer. |

## Componentes / Components

| Componente / Component | Responsabilidad / Responsibility |
|---|---|
| `bot.py` | Inicializa el cliente Discord, carga módulos y sincroniza el árbol de comandos. / Initializes the Discord client, loads modules, and syncs the command tree. |
| `core/config.py` | Lee variables de entorno y valida configuración obligatoria. / Reads environment variables and validates required configuration. |
| `core/database.py` | Maneja SQLite y migraciones idempotentes. / Manages SQLite and idempotent migrations. |
| `core/embeds.py` | Construye respuestas visuales coherentes por categoría. / Builds coherent visual responses by category. |
| `core/permissions.py` | Centraliza verificaciones de servidor, canal y permisos. / Centralizes guild, channel, and permission checks. |
| `core/catalog.py` | Declara las 169 acciones slash y sus metadatos. / Declares the 169 slash actions and their metadata. |
| `services/` | Encapsula economía, tickets, giveaways, tareas, moderación y configuración. / Encapsulates economy, tickets, giveaways, tasks, moderation, and settings. |
| `cogs/` | Registra cada grupo de comandos de Discord y delega al servicio correcto. / Registers each Discord command group and delegates to the correct service. |

## Persistencia / Persistence

La configuración de ejemplo utiliza SQLite para que el proyecto pueda ejecutarse sin infraestructura adicional. El archivo de base de datos no se versiona. Las tablas se crean al inicio y contienen claves de servidor para evitar mezclar datos entre comunidades. Para una instalación a gran escala, la capa de repositorios puede sustituirse por PostgreSQL sin reescribir los comandos.

The sample configuration uses SQLite so the project can run without additional infrastructure. The database file is not versioned. Tables are created at startup and contain guild keys to prevent data from different communities from mixing. For a larger deployment, the repository layer can be replaced by PostgreSQL without rewriting commands.

## Permisos y seguridad / Permissions and security

Las acciones administrativas requieren los permisos nativos apropiados, como administrar mensajes, miembros, roles o canales. LumenGuild no incluye self-bot, automatización sobre cuentas de usuario, recolección de tokens, spam, evasión de controles, escaneo ofensivo ni ejecución remota. Los módulos de seguridad ofrecen orientación defensiva, revisión local de texto y plantillas de respuesta.

Administrative actions require the appropriate native permissions, such as managing messages, members, roles, or channels. LumenGuild does not include self-bot behavior, automation over user accounts, token collection, spam, control evasion, offensive scanning, or remote execution. The security modules provide defensive guidance, local text review, and response templates.

## Instalación de la aplicación / App installation

Las instrucciones de instalación usan los alcances `bot` y `applications.commands`, que permiten agregar la aplicación y exponer comandos de aplicación en un servidor autorizado.[1][2] El token del bot se mantiene exclusivamente en una variable de entorno y nunca debe añadirse a Git.

The installation instructions use the `bot` and `applications.commands` scopes, which allow the application to be added and expose application commands in an authorized server.[1][2] The bot token stays exclusively in an environment variable and must never be added to Git.

## Referencias / References

[1]: https://docs.discord.com/developers/interactions/application-commands "Discord Developer Documentation: Application Commands"
[2]: https://docs.discord.com/developers/topics/oauth2 "Discord Developer Documentation: OAuth2"
