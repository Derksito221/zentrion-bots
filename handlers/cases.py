# -*- coding: utf-8 -*-
"""Handler de la sección Casos reales."""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.messages import CASES_REAL


async def show_cases(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra los 3 escenarios de casos reales."""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ Volver al menú", callback_data="menu")]
    ])

    await update.callback_query.edit_message_text(
        text=CASES_REAL,
        reply_markup=keyboard
    )
    await update.callback_query.answer()
