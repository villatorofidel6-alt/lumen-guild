# Instalación y configuración / Installation and configuration

## Español

LumenGuild se entrega como código abierto: cada comunidad puede ejecutar su propia instancia, revisar el código y extender las categorías sin compartir su token con este repositorio. Discord usa el modelo de comandos de aplicación para los slash commands; el alcance `applications.commands` permite autorizarlos en una instalación y también se incluye automáticamente al solicitar el alcance `bot`.[1]

### 1. Crear una aplicación de Discord

Entra al [Discord Developer Portal](https://discord.com/developers/applications), crea una aplicación, abre la pestaña **Bot** y genera un token. Guárdalo solo en un gestor de secretos o en tu archivo `.env` local. Discord advierte que las credenciales de aplicación deben mantenerse seguras; no las pegues en commits, capturas ni mensajes.[2]

| Ajuste | Valor recomendado | Motivo |
|---|---|---|
| **Public Bot** | Actívalo solo si deseas que otros instalen tu propia instancia. | Controla quién puede añadir tu aplicación. |
| **Guild Members Intent** | Activado. | LumenGuild consulta miembros concretos para roles, tickets y moderación. Los intents privilegiados deben activarse en el portal y en el código.[3][4] |
| **Message Content Intent** | No es necesario para los slash commands actuales. | El bot opera principalmente mediante interacciones y no procesa comandos de prefijo. |
| **Presences Intent** | No es necesario. | LumenGuild no registra actividad ni presencia de usuarios. |

### 2. Instalar la aplicación en un servidor autorizado

En **OAuth2 → URL Generator**, selecciona los alcances `bot` y `applications.commands`. Selecciona únicamente los permisos que necesita la configuración que activarás. Las funciones de tickets y moderación requieren permisos adicionales, pero no es recomendable otorgar permisos elevados si no vas a usar esas funciones.

> Para una configuración de pruebas, empieza con un servidor propio y un rol de bot situado por encima de los roles que el bot deba administrar. Discord aplica jerarquía de roles y el bot no puede gestionar roles superiores o iguales al suyo.

### 3. Instalar dependencias y configurar el entorno

```bash
git clone https://github.com/villatorofidel6-alt/lumen-guild.git
cd lumen-guild
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

Configura como mínimo:

```dotenv
DISCORD_TOKEN=tu_token_privado_aqui
DATABASE_PATH=data/lumenguild.sqlite3
DEFAULT_LOCALE=es
EMBED_COLOR=0x7C3AED
```

Para desarrollo local, agrega el ID del servidor de pruebas:

```dotenv
DISCORD_DEV_GUILD_ID=123456789012345678
```

Los comandos de servidor se actualizan de forma inmediata durante pruebas, mientras que los comandos globales se sincronizan para una instalación pública cuando estén listos.[1]

### 4. Iniciar y validar

```bash
lumenguild
```

En Discord, comprueba primero `/help home`, `/utility ping` y `/config overview`. Para publicar un centro visual de atención, ejecuta `/tickets panel`; el mensaje incluirá el botón persistente **🎫 Abrir ticket**.

### 5. Ejecutar comprobaciones de calidad

```bash
ruff check src tests
pytest -q
```

La base de datos SQLite y `.env` permanecen fuera de Git. Haz copias de respaldo privadas de la base si tu comunidad necesita conservar economía, tareas, tickets o sorteos.

### Solución de problemas

| Síntoma | Revisión recomendada |
|---|---|
| Los slash commands no aparecen. | Verifica los alcances `bot` y `applications.commands`, el ID de desarrollo y que el proceso haya iniciado sin errores. |
| El bot no puede moderar o asignar un rol. | Revisa los permisos de Discord y sitúa el rol del bot por encima del rol que gestionará. |
| Los comandos con miembros fallan. | Activa **Guild Members Intent** en el portal y reinicia el proceso. |
| No llegan recordatorios. | Comprueba que la persona permita mensajes directos desde el servidor. |
| El bot no abre tickets. | Otorga permisos para gestionar canales y verifica que el rol del bot pueda ver la categoría objetivo. |

## English

LumenGuild is distributed as open source: every community can run its own instance, audit the code, and extend categories without sharing a token with this repository. Create a Discord application, add a bot user, install it with the `bot` and `applications.commands` scopes, and enable **Guild Members Intent**. Install the package, copy `.env.example` to `.env`, set `DISCORD_TOKEN`, and start the process with `lumenguild`.

Use `DISCORD_DEV_GUILD_ID` for a private development server. Confirm the installation with `/help home`, `/utility ping`, and `/config overview`. The ticket entry panel is published with `/tickets panel` and includes a persistent **🎫 Abrir ticket** button.

Keep `.env` and the SQLite database private. They are ignored by Git because they may contain a bot token and community-specific operational data.

## References

[1]: https://docs.discord.com/developers/interactions/application-commands "Discord Developer Documentation: Application Commands"
[2]: https://docs.discord.com/developers/topics/oauth2 "Discord Developer Documentation: OAuth2"
[3]: https://docs.discord.com/developers/events/gateway "Discord Developer Documentation: Gateway and Intents"
[4]: https://discordpy.readthedocs.io/en/latest/intents.html "discord.py Documentation: A Primer to Gateway Intents"
