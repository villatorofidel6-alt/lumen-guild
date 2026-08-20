# Catálogo de comandos / Command catalogue

LumenGuild registra **169 acciones slash** distribuidas en trece grupos. En Discord se invocan como `/grupo accion`; por ejemplo, `/economy balance` o `/tickets open`. Los comandos se agrupan para conservar una interfaz clara y respetar el modelo de comandos de aplicación de Discord.[1]

LumenGuild registers **169 slash actions** across thirteen groups. In Discord, invoke them as `/group action`; for example, `/economy balance` or `/tickets open`. Commands are grouped to keep the interface clear and align with Discord’s application-command model.[1]

| Grupo / Group | Acciones / Actions | Propósito / Purpose |
|---|---:|---|
| `/config` | 13 | Ajustes visuales y operativos por servidor. / Per-server visual and operational settings. |
| `/admin` | 14 | Administración de canales, roles y controles. / Channel, role, and control administration. |
| `/moderation` | 12 | Acciones de moderación y registro de casos. / Moderation actions and case tracking. |
| `/tickets` | 8 | Atención privada, reclamación y transcript. / Private support, claiming, and transcript. |
| `/giveaway` | 18 | Sorteos persistentes y gestión de participantes. / Persistent giveaways and participant management. |
| `/economy` | 18 | Monedero, tienda y progreso por comunidad. / Wallet, shop, and community progress. |
| `/utility` | 12 | Información y herramientas del servidor. / Server information and tools. |
| `/productivity` | 13 | Tareas, notas, recordatorios y foco. / Tasks, notes, reminders, and focus. |
| `/community` | 14 | Encuestas, reputación, sugerencias y comunidad. / Polls, reputation, suggestions, and community. |
| `/fun` | 13 | Entretenimiento breve y seguro. / Lightweight, safe entertainment. |
| `/developer` | 14 | Utilidades de programación y formato. / Programming and formatting utilities. |
| `/security` | 14 | Ayudas defensivas y plantillas de seguridad. / Defensive helpers and security templates. |
| `/help` | 6 | Ayuda contextual y transparencia. / Contextual help and transparency. |
| **Total** | **169** | Acciones funcionales organizadas por categoría. / Functional actions organized by category. |

## `/config` — 13 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `overview` | Muestra la configuración actual. / Displays the current configuration. |
| `language` | Define el idioma de respuestas. / Sets the response language. |
| `theme` | Define el tema cromático de embeds. / Sets the embed color theme. |
| `timezone` | Define la zona horaria del servidor. / Sets the server time zone. |
| `log-channel` | Define el canal de registros. / Sets the logging channel. |
| `mod-log-channel` | Define el canal de moderación. / Sets the moderation log channel. |
| `welcome-channel` | Define el canal de bienvenida. / Sets the welcome channel. |
| `welcome-message` | Guarda el mensaje de bienvenida. / Saves the welcome message. |
| `leveling` | Activa o desactiva niveles. / Enables or disables levels. |
| `tickets-category` | Define la categoría de tickets. / Sets the ticket category. |
| `staff-role` | Define el rol de atención. / Sets the support staff role. |
| `reset` | Restablece ajustes no sensibles. / Resets non-sensitive settings. |
| `export` | Resume la configuración exportable. / Summarizes exportable settings. |

## `/admin` — 14 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `server` | Resume el estado administrativo. / Summarizes administrative status. |
| `lock` | Bloquea el envío en el canal actual. / Locks sending in the current channel. |
| `unlock` | Restaura el envío en el canal actual. / Restores sending in the current channel. |
| `slowmode` | Ajusta el modo lento. / Adjusts slow mode. |
| `nickname` | Cambia un apodo autorizado. / Changes an authorized nickname. |
| `role-add` | Añade un rol gestionable. / Adds a manageable role. |
| `role-remove` | Retira un rol gestionable. / Removes a manageable role. |
| `channel-create` | Crea un canal de texto. / Creates a text channel. |
| `channel-delete` | Elimina un canal tras confirmación. / Deletes a channel after confirmation. |
| `announcement` | Publica un anuncio con embed. / Posts an embed announcement. |
| `backup-create` | Genera un resumen de estructura. / Generates a structure summary. |
| `backup-list` | Muestra respaldos de estructura. / Shows structure backups. |
| `invite-settings` | Revisa ajustes de invitaciones. / Reviews invite settings. |
| `automod-status` | Informa del estado de Automod. / Reports Automod status. |

## `/moderation` — 12 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `warn` | Registra una advertencia con motivo. / Records a warning with reason. |
| `warnings` | Muestra advertencias de un miembro. / Shows a member’s warnings. |
| `clear-warnings` | Limpia advertencias de un miembro. / Clears a member’s warnings. |
| `kick` | Expulsa un miembro autorizado. / Kicks an authorized member. |
| `ban` | Banea un miembro autorizado. / Bans an authorized member. |
| `unban` | Revoca un baneo por ID. / Revokes a ban by ID. |
| `timeout` | Aplica una pausa temporal. / Applies a temporary timeout. |
| `untimeout` | Retira una pausa temporal. / Removes a temporary timeout. |
| `purge` | Elimina mensajes según un límite validado. / Deletes messages with a validated limit. |
| `case` | Consulta un caso de moderación. / Views a moderation case. |
| `notes` | Añade o consulta notas del equipo. / Adds or views staff notes. |
| `modlog` | Resume registros de moderación. / Summarizes moderation logs. |

## `/tickets` — 8 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `open` | Crea un ticket privado. / Creates a private ticket. |
| `close` | Cierra el ticket actual. / Closes the current ticket. |
| `add` | Añade un participante. / Adds a participant. |
| `remove` | Retira un participante. / Removes a participant. |
| `rename` | Renombra el ticket. / Renames the ticket. |
| `claim` | Asigna el ticket a un miembro del staff. / Assigns the ticket to a staff member. |
| `transcript` | Genera un transcript textual. / Generates a text transcript. |
| `panel` | Publica el panel de apertura. / Posts the opening panel. |

## `/giveaway` — 18 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `start` | Inicia un sorteo con duración. / Starts a timed giveaway. |
| `end` | Finaliza y selecciona ganadores. / Ends and selects winners. |
| `reroll` | Repite la selección de ganadores. / Re-runs winner selection. |
| `pause` | Pausa un sorteo activo. / Pauses an active giveaway. |
| `resume` | Reanuda un sorteo. / Resumes a giveaway. |
| `list` | Lista sorteos del servidor. / Lists server giveaways. |
| `info` | Muestra datos de un sorteo. / Shows giveaway details. |
| `join` | Registra al autor como participante. / Registers the caller as participant. |
| `leave` | Retira al autor del sorteo. / Removes the caller from a giveaway. |
| `settings` | Consulta reglas de sorteo. / Shows giveaway rules. |
| `create-channel` | Crea un canal de sorteos. / Creates a giveaway channel. |
| `blacklist-add` | Restringe un usuario de sorteos. / Restricts a user from giveaways. |
| `blacklist-remove` | Quita una restricción. / Removes a restriction. |
| `blacklist-list` | Lista restricciones. / Lists restrictions. |
| `winners` | Muestra ganadores registrados. / Shows recorded winners. |
| `history` | Muestra historial. / Shows history. |
| `announce` | Publica un aviso de sorteo. / Posts a giveaway notice. |
| `clear` | Limpia registros cerrados. / Clears closed records. |

## `/economy` — 18 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `balance` | Consulta saldo y banco. / Checks wallet and bank. |
| `daily` | Reclama la recompensa diaria. / Claims the daily reward. |
| `weekly` | Reclama la recompensa semanal. / Claims the weekly reward. |
| `work` | Realiza una acción de trabajo con espera. / Performs a cooldown-based work action. |
| `crime` | Realiza una acción de riesgo ficticia y no monetaria. / Performs a fictional, non-monetary risk action. |
| `deposit` | Mueve monedas al banco. / Moves coins into the bank. |
| `withdraw` | Retira monedas del banco. / Withdraws coins from the bank. |
| `transfer` | Transfiere monedas entre miembros. / Transfers coins between members. |
| `leaderboard` | Muestra el ranking del servidor. / Shows the server ranking. |
| `inventory` | Consulta inventario. / Checks inventory. |
| `shop` | Muestra la tienda. / Shows the shop. |
| `shop-add` | Añade un artículo de tienda. / Adds a shop item. |
| `buy` | Compra un artículo. / Buys an item. |
| `sell` | Vende un artículo. / Sells an item. |
| `profile` | Muestra perfil económico. / Shows economy profile. |
| `rank` | Muestra posición de un miembro. / Shows a member rank. |
| `settings` | Muestra reglas de economía. / Shows economy rules. |
| `reset` | Restablece economía con permisos. / Resets economy with permissions. |

## `/utility` — 12 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `ping` | Mide la latencia del bot. / Measures bot latency. |
| `avatar` | Muestra el avatar del autor. / Shows the caller’s avatar. |
| `user-info` | Muestra información del autor. / Shows caller information. |
| `server-info` | Muestra información del servidor. / Shows server information. |
| `channel-info` | Muestra información del canal. / Shows channel information. |
| `role-info` | Lista roles del autor. / Lists caller roles. |
| `bot-info` | Muestra estado del bot. / Shows bot status. |
| `member-count` | Muestra el conteo de miembros. / Shows member count. |
| `clock` | Muestra hora configurada. / Shows configured time. |
| `calendar` | Muestra la fecha actual. / Shows current date. |
| `invite-info` | Resume invitaciones visibles. / Summarizes visible invites. |
| `emoji-list` | Resume emojis del servidor. / Summarizes server emojis. |

## `/productivity` — 13 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `task-add` | Añade una tarea privada. / Adds a private task. |
| `task-list` | Lista tareas propias. / Lists personal tasks. |
| `task-done` | Marca una tarea terminada. / Marks a task as done. |
| `task-remove` | Elimina una tarea propia. / Removes a personal task. |
| `task-clear` | Limpia tareas completadas. / Clears completed tasks. |
| `reminder-add` | Crea un recordatorio. / Creates a reminder. |
| `reminder-list` | Lista recordatorios propios. / Lists personal reminders. |
| `reminder-remove` | Elimina un recordatorio. / Removes a reminder. |
| `pomodoro` | Inicia una sesión de foco. / Starts a focus session. |
| `start-focus` | Registra foco manual. / Registers manual focus. |
| `stop-focus` | Finaliza foco manual. / Ends manual focus. |
| `note-add` | Añade una nota privada. / Adds a private note. |
| `note-list` | Lista notas propias. / Lists personal notes. |

## `/community` — 14 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `poll` | Publica una encuesta con reacciones. / Posts a reaction poll. |
| `close-poll` | Cierra una encuesta registrada. / Closes a registered poll. |
| `suggestion` | Envía una sugerencia. / Sends a suggestion. |
| `feedback` | Envía feedback al canal configurado. / Sends feedback to the configured channel. |
| `level` | Muestra nivel comunitario. / Shows community level. |
| `leaderboard` | Muestra ranking comunitario. / Shows community ranking. |
| `profile` | Muestra perfil comunitario. / Shows community profile. |
| `rep` | Da reputación con límites. / Gives rate-limited reputation. |
| `rep-leaderboard` | Muestra ranking de reputación. / Shows reputation ranking. |
| `announce` | Publica un aviso comunitario. / Posts a community announcement. |
| `afk` | Marca AFK al autor. / Marks the caller as AFK. |
| `afk-clear` | Quita estado AFK. / Clears AFK status. |
| `welcome-preview` | Previsualiza bienvenida. / Previews welcome message. |
| `rules` | Muestra reglas configuradas. / Shows configured rules. |

## `/fun` — 13 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `8ball` | Responde una pregunta ligera. / Answers a lightweight question. |
| `coinflip` | Lanza una moneda. / Flips a coin. |
| `dice` | Lanza dados validados. / Rolls validated dice. |
| `choose` | Elige entre opciones. / Chooses between options. |
| `compliment` | Genera un cumplido respetuoso. / Generates a respectful compliment. |
| `joke` | Muestra un chiste seguro. / Shows a safe joke. |
| `quote` | Muestra una frase original breve. / Shows a short original quote. |
| `ship` | Genera un porcentaje lúdico. / Generates a playful percentage. |
| `rps` | Juega piedra, papel o tijeras. / Plays rock, paper, scissors. |
| `guess` | Inicia una adivinanza simple. / Starts a simple guessing prompt. |
| `trivia` | Muestra una pregunta de trivia. / Shows a trivia prompt. |
| `hangman` | Inicia una palabra para adivinar. / Starts a word prompt. |
| `would-you-rather` | Muestra una elección inocua. / Shows a harmless choice. |

## `/developer` — 14 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `json-format` | Da un ejemplo de formato JSON. / Provides a JSON formatting example. |
| `json-minify` | Explica minificación JSON. / Explains JSON minification. |
| `json-validate` | Muestra una guía de validación JSON. / Shows a JSON validation guide. |
| `hash` | Genera una huella SHA-256 de texto. / Generates a SHA-256 text fingerprint. |
| `base64-encode` | Explica codificación Base64. / Explains Base64 encoding. |
| `base64-decode` | Explica decodificación Base64. / Explains Base64 decoding. |
| `uuid` | Genera un UUID. / Generates a UUID. |
| `regex-test` | Muestra una guía de regex segura. / Shows a safe regex guide. |
| `semver` | Explica SemVer. / Explains SemVer. |
| `code-stats` | Muestra criterios de métricas de código. / Shows code metric criteria. |
| `markdown-preview` | Muestra sintaxis Markdown. / Shows Markdown syntax. |
| `cron-explain` | Explica cron de seis campos. / Explains six-field cron. |
| `env-check` | Muestra prácticas seguras para `.env`. / Shows safe `.env` practices. |
| `unicode` | Muestra información Unicode. / Shows Unicode information. |

## `/security` — 14 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `password-check` | Explica cómo evaluar una contraseña sin guardarla. / Explains how to evaluate a password without storing it. |
| `url-check` | Guía de revisión defensiva de URLs. / Defensive URL review guide. |
| `phishing-check` | Checklist contra phishing. / Anti-phishing checklist. |
| `permissions-check` | Guía de mínimos privilegios. / Least-privilege guide. |
| `secret-check` | Lista controles contra secretos expuestos. / Lists exposed-secret controls. |
| `hash-text` | Explica verificación de hashes. / Explains hash verification. |
| `security-headers` | Describe cabeceras web defensivas. / Describes defensive web headers. |
| `domain-guide` | Lista señales para evaluar dominios. / Lists domain-evaluation signals. |
| `incident-template` | Genera plantilla de respuesta a incidentes. / Generates an incident-response template. |
| `report-template` | Genera plantilla de reporte responsable. / Generates a responsible-report template. |
| `policy-template` | Genera política de seguridad base. / Generates a baseline security policy. |
| `checklist` | Muestra checklist de endurecimiento. / Shows a hardening checklist. |
| `safe-link` | Explica apertura segura de enlaces. / Explains safe link opening. |
| `threat-level` | Explica niveles de severidad. / Explains severity levels. |

## `/help` — 6 acciones / actions

| Acción / Action | Uso / Use |
|---|---|
| `home` | Muestra categorías principales. / Shows primary categories. |
| `category` | Describe una categoría. / Describes a category. |
| `command` | Describe una acción. / Describes an action. |
| `about` | Muestra información del proyecto. / Shows project information. |
| `privacy` | Muestra el enfoque de privacidad. / Shows the privacy approach. |
| `invite` | Explica cómo generar una URL de invitación. / Explains how to generate an invite URL. |

## Referencias / References

[1]: https://docs.discord.com/developers/interactions/application-commands "Discord Developer Documentation: Application Commands"
