# -*- coding: utf-8 -*-
"""Handlers de la sección Premium con integración a Supabase (flujo simple y manual)."""

import logging
import os

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database.premium_repository import (
    create_premium_request,
    set_proof_message,
    approve_request,
    reject_request,
    get_request,
)
from database.supabase_client import supabase_insert

logger = logging.getLogger(__name__)

PLAN_NAME = os.environ.get("PLAN_NAME", "Premium Fundador")
PREMIUM_PRICE = os.environ.get("PREMIUM_PRICE", "7")
PAYMENT_METHODS_TEXT = os.environ.get(
    "PAYMENT_METHODS_TEXT",
    "USDT Binance (TRC20) o Pago Móvil",
)
PREMIUM_CHANNEL_LINK = os.environ.get("PREMIUM_CHANNEL_LINK", "")
ACTIVATION_URL = os.environ.get(
    "ACTIVATION_URL",
    "https://zentrion-digital.netlify.app/curso",
)
ADMIN_CHANNEL_ID = int(os.environ.get("ADMIN_CHANNEL_ID", "0") or "0")


async def show_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra beneficios clave, precio y CTA simple para unirse."""
    user_id = update.effective_user.id
    try:
        supabase_insert(
            "user_metrics",
            {"user_id": user_id, "action": "premium_info_click"},
        )
    except Exception as exc:  # pragma: no cover - logging defensivo
        logger.warning("No se pudo registrar métrica premium_info_click: %s", exc)

    text = (
        f"💎 {PLAN_NAME}\n\n"
        f"Inversión única: ${PREMIUM_PRICE}\n\n"
        "- Aprende a detectar estafas reales en contexto.\n"
        "- Acceso a entrenamientos guiados y casos prácticos.\n"
        "- Acompañamiento en un canal privado.\n\n"
        "Si ya estás decidido, inicia tu solicitud y te guiaremos paso a paso."
    )

    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("Quiero unirme", callback_data="premium_join")]]
    )

    await update.callback_query.edit_message_text(text=text, reply_markup=keyboard)
    await update.callback_query.answer()


async def premium_join(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Crea registro en Supabase (status=pending) y pide comprobante de pago."""
    query = update.callback_query
    user = query.from_user
    user_id = user.id

    try:
        row = create_premium_request(
            user_id=user_id,
            username=user.username or "",
        )
        request_id = row.get("id")
        context.user_data["current_premium_request_id"] = request_id

        try:
            supabase_insert(
                "user_metrics",
                {"user_id": user_id, "action": "premium_join_click"},
            )
        except Exception as exc:  # pragma: no cover
            logger.warning("No se pudo registrar métrica premium_join_click: %s", exc)

    except Exception as exc:
        logger.error("Error creando solicitud premium: %s", exc)
        await query.edit_message_text(
            "En este momento no pudimos registrar tu solicitud Premium.\n"
            "Por favor, inténtalo de nuevo más tarde."
        )
        await query.answer(show_alert=True)
        return

    text = (
        f"✅ Hemos registrado tu interés en {PLAN_NAME}.\n\n"
        f"Importe a pagar: ${PREMIUM_PRICE}.\n\n"
        f"{PAYMENT_METHODS_TEXT}\n\n"
        "Cuando hayas realizado el pago, pulsa el botón de abajo y envía tu comprobante."
    )

    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "Ya pagué, enviar comprobante",
                    callback_data=f"premium_send_proof:{request_id}",
                )
            ]
        ]
    )

    await query.edit_message_text(text=text, reply_markup=keyboard)
    await query.answer()


async def premium_send_proof(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Indica al usuario que envíe la captura y guarda el request_id en memoria."""
    query = update.callback_query
    data = query.data or ""

    try:
        if ":" in data:
            _, request_id_str = data.split(":", 1)
            request_id = int(request_id_str)
        else:
            request_id = context.user_data.get("current_premium_request_id")
        if not request_id:
            await query.answer("No encontramos tu solicitud. Inicia de nuevo el proceso.", show_alert=True)
            return
    except (ValueError, AttributeError):
        await query.answer("Solicitud no válida.", show_alert=True)
        return

    context.user_data["pending_proof_request_id"] = request_id

    text = (
        "Perfecto. Ahora envía la captura de tu pago en este chat "
        "como foto o archivo adjunto. Nuestro equipo la revisará y "
        "te responderá por aquí."
    )

    await query.edit_message_text(text=text)
    await query.answer()


async def handle_premium_proof(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Recibe comprobante (foto/documento), guarda en Supabase y reenvía al canal admin."""
    request_id = context.user_data.get("pending_proof_request_id")
    if not request_id:
        return

    message = update.effective_message
    user = update.effective_user
    user_id = user.id

    if not message.photo and not message.document:
        await message.reply_text(
            "Para validar tu pago, por favor envía una captura como foto o archivo adjunto."
        )
        return

    chat_id = message.chat_id
    message_id = message.message_id
    proof_message_id = f"{chat_id}:{message_id}"

    proof_url = ""
    try:
        if message.photo:
            proof_url = message.photo[-1].file_id
        elif message.document:
            proof_url = message.document.file_id
    except Exception as exc:  # pragma: no cover
        logger.error("Error leyendo archivo de comprobante: %s", exc)
        await message.reply_text(
            "Tuvimos un problema leyendo tu archivo. Intenta enviar la captura de nuevo."
        )
        return

    try:
        set_proof_message(int(request_id), proof_message_id, proof_url)
        try:
            supabase_insert(
                "user_metrics",
                {"user_id": user_id, "action": "premium_proof_sent"},
            )
        except Exception as exc:  # pragma: no cover
            logger.warning("No se pudo registrar métrica premium_proof_sent: %s", exc)
    except Exception as exc:
        logger.error("Error guardando comprobante en Supabase: %s", exc)
        await message.reply_text(
            "Hemos recibido tu mensaje, pero no pudimos registrar el comprobante en el sistema.\n"
            "Nuestro equipo lo revisará manualmente."
        )
        return

    forwarded_ok = False
    if ADMIN_CHANNEL_ID:
        try:
            await context.bot.forward_message(
                chat_id=ADMIN_CHANNEL_ID,
                from_chat_id=chat_id,
                message_id=message_id,
            )

            keyboard = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            "Aprobar",
                            callback_data=f"premium_approve:{request_id}",
                        ),
                        InlineKeyboardButton(
                            "Rechazar",
                            callback_data=f"premium_reject:{request_id}",
                        ),
                    ]
                ]
            )

            admin_text = (
                f"Solicitud Premium #{request_id}\n"
                f"Usuario: @{user.username or user.id}\n"
                f"Plan: {PLAN_NAME}\n"
                f"Importe: ${PREMIUM_PRICE}"
            )

            await context.bot.send_message(
                chat_id=ADMIN_CHANNEL_ID,
                text=admin_text,
                reply_markup=keyboard,
            )
            forwarded_ok = True
        except Exception as exc:  # pragma: no cover
            logger.error("Error reenviando comprobante al canal admin: %s", exc)

    context.user_data.pop("pending_proof_request_id", None)

    if forwarded_ok:
        await message.reply_text(
            "✅ Tu comprobante se ha registrado y ha sido enviado a nuestro equipo.\n"
            "Te responderemos por aquí cuando se revise tu pago."
        )
    else:
        await message.reply_text(
            "✅ Tu comprobante se ha registrado correctamente.\n"
            "Estamos teniendo un problema para reenviarlo al canal interno, "
            "pero nuestro equipo lo revisará manualmente."
        )


async def premium_approve(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Marca la solicitud como aprobada y avisa al usuario (sin automatizar tokens)."""
    query = update.callback_query
    data = query.data or ""

    try:
        _, request_id_str = data.split(":", 1)
        request_id = int(request_id_str)
    except (ValueError, AttributeError):
        await query.answer("Solicitud no válida.", show_alert=True)
        return

    try:
        req = get_request(request_id)
    except Exception as exc:
        logger.error("Error obteniendo solicitud premium: %s", exc)
        await query.answer("No se pudo cargar la solicitud.", show_alert=True)
        return

    if not req:
        await query.answer("No se encontró la solicitud.", show_alert=True)
        return

    user_id = req.get("user_id")
    if not user_id:
        await query.answer("Solicitud sin usuario asociado.", show_alert=True)
        return

    try:
        approve_request(request_id, token="", expires_at="")
    except Exception as exc:
        logger.error("Error marcando solicitud como aprobada: %s", exc)
        await query.answer("No se pudo actualizar la solicitud.", show_alert=True)
        return

    text = (
        "🎉 Tu pago ha sido aprobado.\n\n"
        "Nuestro equipo te enviará los detalles de acceso al contenido Premium "
        "y al canal privado en las próximas horas.\n\n"
        f"Si aún no lo has hecho, guarda esta web para activaciones futuras:\n{ACTIVATION_URL}"
    )

    try:
        await context.bot.send_message(chat_id=user_id, text=text)
    except Exception as exc:  # pragma: no cover
        logger.error("Error enviando mensaje de aprobación al usuario: %s", exc)

    await query.answer("Solicitud aprobada.", show_alert=False)


async def premium_reject(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Rechaza la solicitud y notifica al usuario de forma clara."""
    query = update.callback_query
    data = query.data or ""

    try:
        _, request_id_str = data.split(":", 1)
        request_id = int(request_id_str)
    except (ValueError, AttributeError):
        await query.answer("Solicitud no válida.", show_alert=True)
        return

    try:
        req = get_request(request_id)
    except Exception as exc:
        logger.error("Error obteniendo solicitud premium: %s", exc)
        await query.answer("No se pudo cargar la solicitud.", show_alert=True)
        return

    if not req:
        await query.answer("No se encontró la solicitud.", show_alert=True)
        return

    user_id = req.get("user_id")

    try:
        reject_request(request_id)
    except Exception as exc:
        logger.error("Error marcando solicitud como rechazada: %s", exc)
        await query.answer("No se pudo actualizar la solicitud.", show_alert=True)
        return

    if user_id:
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    "Tu comprobante de pago no pudo ser validado.\n"
                    "Si crees que se trata de un error, responde a este mensaje y "
                    "nuestro equipo revisará tu caso manualmente."
                ),
            )
        except Exception as exc:  # pragma: no cover
            logger.error("Error enviando mensaje de rechazo al usuario: %s", exc)

    await query.answer("Solicitud rechazada.", show_alert=False)
