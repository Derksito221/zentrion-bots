# -*- coding: utf-8 -*-
"""Repositorio de solicitudes Premium usando Supabase."""

from typing import Any, Dict, Optional

from .supabase_client import supabase_insert, supabase_update, supabase_select

TABLE = "premium_requests"


def create_premium_request(user_id: int, username: str) -> Dict[str, Any]:
    """Crea una solicitud premium con status=pending."""
    data = {
        "user_id": user_id,
        "username": username,
        "status": "pending",
    }
    return supabase_insert(TABLE, data)


def set_proof_message(
    request_id: int, proof_message_id: str, proof_url: str
) -> Dict[str, Any]:
    """Actualiza la solicitud con los datos del comprobante."""
    data = {
        "proof_message_id": proof_message_id,
        "proof_url": proof_url,
    }
    return supabase_update(TABLE, data, request_id)


def approve_request(
    request_id: int, token: str, expires_at: str
) -> Dict[str, Any]:
    """Aprueba la solicitud y guarda token y expiración."""
    data = {
        "status": "approved",
        "access_token": token,
        "expires_at": expires_at,
    }
    return supabase_update(TABLE, data, request_id)


def reject_request(request_id: int) -> Dict[str, Any]:
    """Rechaza la solicitud."""
    data = {"status": "rejected"}
    return supabase_update(TABLE, data, request_id)


def get_request(request_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene una solicitud por id."""
    rows = supabase_select(TABLE, {"id": request_id})
    return rows[0] if rows else None
