# -*- coding: utf-8 -*-
"""Handler del test de vulnerabilidad."""

import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.messages import (
    QUESTION_1, QUESTION_2, QUESTION_3,
    OPTIONS_1, OPTIONS_2, OPTIONS_3,
    RESULT_TEMPLATE, SIMULATOR_URL,
)
from utils.scoring import get_result_level
from database.db import register_user, mark_test_start, mark_test_finish, register_simulator_click
from database.supabase_client import supabase_insert

logger = logging.getLogger(__name__)


QUESTIONS = [
    (QUESTION_1, OPTIONS_1),
    (QUESTION_2, OPTIONS_2),
    (QUESTION_3, OPTIONS_3),
]


def build_question_keyboard(options, question_index):
    """Construye el teclado para una pregunta."""
    buttons = []
    for i, (text, _) in enumerate(options):
        buttons.append([InlineKeyboardButton(
            text,
            callback_data=f"test_q{question_index}_a{i}"
        )])
    return InlineKeyboardMarkup(buttons)


async def start_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia el test de vulnerabilidad."""
    user_id = update.effective_user.id
    register_user(user_id)
    mark_test_start(user_id)
    try:
        supabase_insert(
            "user_metrics",
            {"user_id": user_id, "action": "test_start"},
        )
    except Exception as exc:  # pragma: no cover - logging defensivo
        logger.warning("No se pudo registrar métrica de inicio de test: %s", exc)

    context.user_data["test_score"] = 0
    context.user_data["test_question"] = 0

    question_text, options = QUESTIONS[0]
    keyboard = build_question_keyboard(options, 0)

    await update.callback_query.edit_message_text(
        text=question_text,
        reply_markup=keyboard
    )
    await update.callback_query.answer()


async def handle_test_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Procesa la respuesta del usuario en el test."""
    query = update.callback_query
    data = query.data

    if not data.startswith("test_q"):
        return

    parts = data.replace("test_q", "").split("_")
    question_index = int(parts[0])
    answer_index = int(parts[1].replace("a", ""))

    _, options = QUESTIONS[question_index]
    score_add = options[answer_index][1]

    if "test_score" not in context.user_data:
        context.user_data["test_score"] = 0
    context.user_data["test_score"] += score_add

    next_question = question_index + 1

    if next_question < len(QUESTIONS):
        question_text, options = QUESTIONS[next_question]
        keyboard = build_question_keyboard(options, next_question)
        context.user_data["test_question"] = next_question

        await query.edit_message_text(
            text=question_text,
            reply_markup=keyboard
        )
    else:
        score = context.user_data["test_score"]
        user_id = update.effective_user.id
        mark_test_finish(user_id, score)
        try:
            supabase_insert(
                "user_metrics",
                {"user_id": user_id, "action": "test_completed"},
            )
        except Exception as exc:  # pragma: no cover - logging defensivo
            logger.warning("No se pudo registrar métrica de test completado: %s", exc)

        nivel = get_result_level(score)
        result_text = RESULT_TEMPLATE.format(nivel=nivel)

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 Ir al simulador", callback_data="simulator_click")]
        ])

        await query.edit_message_text(
            text=result_text,
            reply_markup=keyboard
        )

    await query.answer()


async def simulator_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Registra clic al simulador y envía el enlace."""
    user_id = update.effective_user.id
    register_simulator_click(user_id)
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        f"🔗 Abre el simulador: {SIMULATOR_URL}"
    )
