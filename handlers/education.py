# -*- coding: utf-8 -*-
"""Handler de la sección Aprender gratis."""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.messages import EDUCATION_TIPS


async def show_education(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra los 3 consejos anti-estafa."""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ Volver al menú", callback_data="menu")]
    ])

    await update.callback_query.edit_message_text(
        text=EDUCATION_TIPS,
        reply_markup=keyboard
    )
    await update.callback_query.answer()
