# -*- coding: utf-8 -*-
"""
Zentrion Bot - Bot de Telegram para educación en seguridad digital.
Modo webhook para producción (Render).
"""

from flask import Flask

health_app = Flask(__name__)

@health_app.route("/")
def health():
    return "OK", 200

import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from handlers.start import start_command, main_menu_callback
from handlers.test import start_test, handle_test_answer, simulator_click
from handlers.education import show_education
from handlers.cases import show_cases
from handlers.premium import (
    show_premium,
    premium_join,
    premium_send_proof,
    handle_premium_proof,
    premium_approve,
    premium_reject,
)
from database.db import init_db

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Variables de entorno
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "https://tu-app.onrender.com")


def setup_handlers(application: Application):
    """Configura todos los handlers del bot."""
    application.add_handler(CommandHandler("start", start_command))

    application.add_handler(CallbackQueryHandler(start_test, pattern="^test$"))
    application.add_handler(CallbackQueryHandler(handle_test_answer, pattern="^test_q"))
    application.add_handler(CallbackQueryHandler(simulator_click, pattern="^simulator_click$"))

    application.add_handler(CallbackQueryHandler(show_education, pattern="^education$"))
    application.add_handler(CallbackQueryHandler(show_cases, pattern="^cases$"))
    application.add_handler(CallbackQueryHandler(show_premium, pattern="^premium$"))
    application.add_handler(CallbackQueryHandler(premium_join, pattern="^premium_join$"))
    application.add_handler(
        CallbackQueryHandler(premium_send_proof, pattern="^premium_send_proof")
    )
    application.add_handler(
        CallbackQueryHandler(premium_approve, pattern="^premium_approve:")
    )
    application.add_handler(
        CallbackQueryHandler(premium_reject, pattern="^premium_reject:")
    )

    application.add_handler(
        MessageHandler(
            filters.PHOTO | filters.Document.ALL | filters.TEXT,
            handle_premium_proof,
        )
    )

    application.add_handler(CallbackQueryHandler(main_menu_callback, pattern="^menu$"))


def main():
    """Punto de entrada principal."""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN no configurado. Establece la variable de entorno.")
        return

    init_db()

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

    setup_handlers(application)

    port = int(os.environ.get("PORT", 8443))
    use_webhook = os.environ.get("USE_WEBHOOK", "false").lower() == "true"

    if use_webhook:
        application.run_webhook(
            listen="0.0.0.0",
            port=port,
            url_path="webhook",
            webhook_url=f"{WEBHOOK_URL}/webhook",
        )
    else:
        application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
