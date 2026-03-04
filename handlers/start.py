# -*- coding: utf-8 -*-
"""Handler del comando /start y menú principal."""

import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.messages import WELCOME
from database.db import register_user
from database.supabase_client import supabase_insert

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja el comando /start y muestra el menú principal."""
    user_id = update.effective_user.id
    register_user(user_id)

    try:
        supabase_insert(
            "user_metrics",
            {"user_id": user_id, "action": "start"},
        )
    except Exception as exc:  # pragma: no cover - logging defensivo
        logger.warning("No se pudo registrar métrica de start: %s", exc)

    keyboard = [
        [InlineKeyboardButton("🔐 Hacer mi test de vulnerabilidad", callback_data="test")],
        [InlineKeyboardButton("📚 Aprender gratis", callback_data="education")],
        [InlineKeyboardButton("⚠️ Casos reales", callback_data="cases")],
        [InlineKeyboardButton("💎 Información Premium", callback_data="premium")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(WELCOME, reply_markup=reply_markup)


async def main_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el menú principal desde cualquier callback."""
    keyboard = [
        [InlineKeyboardButton("🔐 Hacer mi test de vulnerabilidad", callback_data="test")],
        [InlineKeyboardButton("📚 Aprender gratis", callback_data="education")],
        [InlineKeyboardButton("⚠️ Casos reales", callback_data="cases")],
        [InlineKeyboardButton("💎 Información Premium", callback_data="premium")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.edit_message_text(
        text=WELCOME,
        reply_markup=reply_markup
    )
    await update.callback_query.answer()
