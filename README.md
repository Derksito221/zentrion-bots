# Zentrion Bot

Bot de Telegram para educación en seguridad digital. Enseña a los usuarios a detectar estafas y trampas antes de que sea tarde.

## Descripción

Zentrion Bot es un MVP profesional y modular que incluye:

- **Sistema de bienvenida** con menú interactivo
- **Test de vulnerabilidad** (3 preguntas) con puntuación automática
- **Resultados** clasificados: Alto Riesgo / Intermedio / Seguro
- **Redirección al simulador web** oficial
- **Sección "Aprender gratis"** con 3 consejos anti-estafa
- **Sección "Casos reales"** con 3 escenarios
- **Sección Premium** con plan de pago, comprobantes y aprobación manual
- **Métricas en Supabase**: usuarios totales, inicio/fin de test, clics al simulador

## Arquitectura

```
/zentrion-bot
    main.py              # Punto de entrada, webhook, configuración
    requirements.txt
    README.md

    /handlers
        start.py         # /start y menú principal
        test.py          # Test de vulnerabilidad
        education.py     # Aprender gratis
        cases.py         # Casos reales
        premium.py       # Información Premium

    /utils
        messages.py      # Textos y mensajes
        scoring.py       # Lógica de puntuación

    /database
        db.py            # Métricas en Supabase
        supabase_client.py   # Cliente REST genérico
        premium_repository.py # CRUD solicitudes Premium
```

## Requisitos

- Python 3.8+
- python-telegram-bot 20.7
- requests

## Variables de entorno

| Variable     | Descripción                          | Ejemplo                          |
|-------------|--------------------------------------|----------------------------------|
| `BOT_TOKEN` | Token del bot de Telegram            | `123456:ABC-DEF...`              |
| `SUPABASE_URL` | URL del proyecto Supabase          | `https://xxx.supabase.co`        |
| `SUPABASE_KEY` | API Key (service_role o anon)     | `eyJ...`                         |
| `ADMIN_CHANNEL_ID` | ID del canal para comprobantes  | `-1001234567890`                 |
| `WEBHOOK_URL` | URL pública del servidor (producción) | `https://zentrion-bot.onrender.com` |
| `USE_WEBHOOK` | `true` para webhook, `false` para polling | `false` (local) / `true` (producción) |
| `PORT`      | Puerto del servidor (producción)     | `8443` (por defecto)             |

Variables opcionales (Premium): `PLAN_NAME`, `PREMIUM_PRICE`, `PAYMENT_METHODS_TEXT`, `PREMIUM_CHANNEL_LINK`, `ACTIVATION_URL`

## Ejecución local

1. Clona o descarga el proyecto.
2. Crea un entorno virtual (recomendado):

   ```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   # source venv/bin/activate   # Linux/Mac
   ```

3. Instala dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Configura el token:

   ```bash
   set BOT_TOKEN=tu_token_aqui
   set USE_WEBHOOK=false
   ```

5. Ejecuta el bot:

   ```bash
   python main.py
   ```

El bot usará **polling** en local (no necesitas webhook ni URL pública).

## Despliegue en Render

1. Crea una cuenta en [Render](https://render.com).
2. Crea un nuevo **Web Service**.
3. Conecta tu repositorio o sube el código.
4. Configura:

   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`
   - **Environment:**
     - `BOT_TOKEN` = tu token de BotFather
     - `WEBHOOK_URL` = `https://tu-servicio.onrender.com` (la URL que te asigne Render)
     - `USE_WEBHOOK` = `true`
     - `PORT` = `10000` (o el que Render indique)

5. Despliega. Render asignará una URL como `https://zentrion-bot-xxxx.onrender.com`.
6. Actualiza `WEBHOOK_URL` con esa URL si es diferente.

## Configuración del webhook

En producción, el bot usa **webhook** (no polling):

- Telegram envía las actualizaciones a `{WEBHOOK_URL}/webhook`.
- El servidor debe ser HTTPS y accesible desde internet.
- Render proporciona HTTPS y dominio automáticamente.

**Importante:** La URL del webhook debe ser exactamente la que configures en `WEBHOOK_URL`. Si cambias el servicio en Render, actualiza esta variable.

## Base de datos (Supabase)

**Tabla `premium_requests`** (Premium):
- `id`, `user_id`, `username`, `status`, `proof_message_id`, `proof_url`, `access_token`, `expires_at`, `created_at`, `updated_at`

**Tabla `user_metrics`** (métricas del bot):
- `user_id`, `started_test`, `finished_test`, `clicks_simulator`, `score`

Crear las tablas en el dashboard de Supabase antes de desplegar.

## Licencia

Proyecto MVP para Zentrion Digital.
