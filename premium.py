# -*- coding: utf-8 -*-
"""
Módulo Premium del bot Zentrion.
Sistema de métodos de pago, comprobantes y concesión de acceso.
Compatible con python-telegram-bot v20+.
"""

import logging
import os
from datetime import datetime, timezone

import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CallbackQueryHandler, MessageHandler, ContextTypes, filters

from handlers.start import main_menu_callback

logger = logging.getLogger(__name__)

# ─── Variables de entorno ───────────────────────────────────────────────────
PLAN_NAME = os.getenv("PLAN_NAME", "Premium Fundador")
PREMIUM_PRICE = os.getenv("PREMIUM_PRICE", "7")
PREMIUM_CHANNEL_LINK = os.getenv("PREMIUM_CHANNEL_LINK", "")
ADMIN_CHANNEL_ID = os.getenv("ADMIN_CHANNEL_ID", "")
SUPABASE_URL = (os.getenv("SUPABASE_URL") or "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

# ─── Textos por método de pago ───────────────────────────────────────────────
TEXT_USDT = """🔹 USDT (TRC20)
Dirección: TQEHkDPLSzJV9KyTwon6xdSfQSc1YzbKs7
Correo asociado: duglita00@hotmail.com

📌 Envía tu comprobante aquí mismo."""

TEXT_PAGO_MOVIL = """📲 Pago Móvil (Tasa BCV)
Teléfono: 0424-1440700
Cédula: 28.185.457
Banco: Banplus (0174) / Mercantil (0105)

📌 Envía tu comprobante aquí mismo."""

TEXT_PAYPAL = """💵 PayPal
Planes disponibles: $10 / $15 / $25
Enlace: https://www.paypal.com/paypalme/duglita00

📌 Envía tu comprobante aquí mismo."""

# Nombres para mostrar en admin
METHOD_LABELS = {
    "pay_usdt": "USDT (TRC20)",
    "pay_pm": "Pago Móvil (BCV)",
    "pay_paypal": "PayPal",
}


async def register_metric(user_id: int, action: str) -> None:
    """Registra un evento en Supabase (user_metrics)."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        logger.warning("SUPABASE_URL o SUPABASE_KEY no configurados; métrica no registrada.")
        return
    try:
        url = f"{SUPABASE_URL}/rest/v1/user_metrics"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=10)
        resp.raise_for_status()
    except Exception as exc:
        logger.warning("No se pudo registrar métrica %s: %s", action, exc)


# ─── Menú Premium (selección de método de pago) ──────────────────────────────
async def show_premium_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra plan, precio y botones de métodos de pago. Registra premium_info_click."""
    query = update.callback_query
    user_id = update.effective_user.id

    await register_metric(user_id, "premium_info_click")

    text = (
        f"Has elegido el plan {PLAN_NAME}.\n"
        f"Precio: ${PREMIUM_PRICE}\n\n"
        "Selecciona tu método de pago:"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 USDT (TRC20)", callback_data="pay_usdt")],
        [InlineKeyboardButton("📲 Pago Móvil (BCV)", callback_data="pay_pm")],
        [InlineKeyboardButton("💵 PayPal", callback_data="pay_paypal")],
        [InlineKeyboardButton("🔙 Volver al menú", callback_data="back_to_menu")],
    ])

    await query.edit_message_text(text=text, reply_markup=keyboard)
    await query.answer()


# ─── Mostrar instrucciones por método ───────────────────────────────────────
async def show_payment_usdt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra datos USDT y marca método elegido."""
    query = update.callback_query
    user_id = update.effective_user.id

    context.user_data["premium_payment_method"] = "pay_usdt"
    await register_metric(user_id, "premium_join_click")

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Volver al menú", callback_data="back_to_menu")],
    ])

    await query.edit_message_text(text=TEXT_USDT, reply_markup=keyboard)
    await query.answer()


async def show_payment_pm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra datos Pago Móvil y marca método elegido."""
    query = update.callback_query
    user_id = update.effective_user.id

    context.user_data["premium_payment_method"] = "pay_pm"
    await register_metric(user_id, "premium_join_click")

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Volver al menú", callback_data="back_to_menu")],
    ])

    await query.edit_message_text(text=TEXT_PAGO_MOVIL, reply_markup=keyboard)
    await query.answer()


async def show_payment_paypal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra datos PayPal y marca método elegido."""
    query = update.callback_query
    user_id = update.effective_user.id

    context.user_data["premium_payment_method"] = "pay_paypal"
    await register_metric(user_id, "premium_join_click")

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Volver al menú", callback_data="back_to_menu")],
    ])

    await query.edit_message_text(text=TEXT_PAYPAL, reply_markup=keyboard)
    await query.answer()


# ─── Volver al menú principal ──────────────────────────────────────────────
async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Vuelve al menú principal usando la función del archivo principal."""
    context.user_data.pop("premium_payment_method", None)
    await main_menu_callback(update, context)


# ─── Recepción de comprobante (foto/archivo) ────────────────────────────────
async def handle_proof(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Recibe comprobante, reenvía al canal admin y registra premium_payment_sent."""
    if not update.message:
        return

    method = context.user_data.get("premium_payment_method")
    if not method:
        return

    user = update.effective_user
    user_id = user.id
    message = update.message

    if not message.photo and not message.document:
        await message.reply_text(
            "Por favor envía tu comprobante como foto o archivo adjunto."
        )
        return

    method_label = METHOD_LABELS.get(method, method)

    await register_metric(user_id, "premium_payment_sent")

    if ADMIN_CHANNEL_ID:
        try:
            await context.bot.forward_message(
                chat_id=int(ADMIN_CHANNEL_ID),
                from_chat_id=message.chat_id,
                message_id=message.message_id,
            )
            admin_text = (
                "Nuevo comprobante recibido.\n"
                f"Usuario: @{user.username or user.id}\n"
                f"ID: {user_id}\n"
                f"Método: {method_label}"
            )
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "Conceder acceso",
                    callback_data=f"premium_grant_access:{user_id}",
                )],
            ])
            await context.bot.send_message(
                chat_id=int(ADMIN_CHANNEL_ID),
                text=admin_text,
                reply_markup=keyboard,
            )
        except Exception as exc:
            logger.error("Error enviando comprobante al canal admin: %s", exc)

    context.user_data.pop("premium_payment_method", None)

    await message.reply_text(
        "✅ Comprobante recibido. Nuestro equipo lo revisará y te contactará."
    )


# ─── Concesión de acceso (admin) ────────────────────────────────────────────
async def grant_access(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Envía al usuario el enlace Premium y registra premium_access_granted."""
    query = update.callback_query
    data = query.data or ""

    try:
        _, user_id_str = data.split(":", 1)
        user_id = int(user_id_str)
    except (ValueError, AttributeError):
        await query.answer("Datos inválidos.", show_alert=True)
        return

    await register_metric(user_id, "premium_access_granted")

    text = (
        "¡Acceso Premium activado! 🎉\n\n"
        "Aquí tienes tu enlace:\n"
        f"{PREMIUM_CHANNEL_LINK or 'Enlace no configurado.'}"
    )

    try:
        await context.bot.send_message(chat_id=user_id, text=text)
    except Exception as exc:
        logger.error("Error enviando enlace Premium al usuario %s: %s", user_id, exc)
        await query.answer("No se pudo enviar el mensaje al usuario.", show_alert=True)
        return

    await query.answer("Acceso concedido.", show_alert=False)


# ─── Registro de handlers ────────────────────────────────────────────────────
def register_premium_handlers(application: Application) -> None:
    """Registra todos los handlers del módulo Premium en la aplicación."""
    application.add_handler(
        CallbackQueryHandler(show_premium_menu, pattern="^premium$")
    )
    application.add_handler(
        CallbackQueryHandler(show_payment_usdt, pattern="^pay_usdt$")
    )
    application.add_handler(
        CallbackQueryHandler(show_payment_pm, pattern="^pay_pm$")
    )
    application.add_handler(
        CallbackQueryHandler(show_payment_paypal, pattern="^pay_paypal$")
    )
    application.add_handler(
        CallbackQueryHandler(back_to_menu, pattern="^back_to_menu$")
    )
    application.add_handler(
        CallbackQueryHandler(grant_access, pattern="^premium_grant_access:")
    )
    application.add_handler(
        MessageHandler(filters.PHOTO | filters.Document.ALL, handle_proof)
    )
    logger.info("Handlers Premium registrados.")
