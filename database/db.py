# -*- coding: utf-8 -*-
"""Módulo de persistencia en Supabase para métricas del bot."""

import logging
from typing import Any, Dict, Optional

from .supabase_client import (
    SUPABASE_URL,
    SUPABASE_KEY,
    supabase_select,
    supabase_upsert,
)

logger = logging.getLogger(__name__)


def init_db() -> None:
    """Las tablas se gestionan en Supabase."""
    return


def _get_user_metrics(user_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene las métricas de un usuario desde Supabase."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    try:
        rows = supabase_select("user_metrics", {"user_id": user_id})
        return rows[0] if rows else None
    except Exception as exc:
        logger.warning("No se pudieron obtener métricas de Supabase: %s", exc)
        return None


def _upsert_user_metrics(data: Dict[str, Any]) -> None:
    """Crea o actualiza las métricas de un usuario en Supabase."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        return
    try:
        supabase_upsert("user_metrics", data)
    except Exception as exc:
        logger.warning("No se pudieron guardar métricas en Supabase: %s", exc)


def register_user(user_id: int) -> None:
    """Registra un usuario nuevo si no existe."""
    existing = _get_user_metrics(user_id)
    if existing is None:
        _upsert_user_metrics({
            "user_id": user_id,
            "started_test": 0,
            "finished_test": 0,
            "clicks_simulator": 0,
            "score": 0,
        })


def mark_test_start(user_id: int) -> None:
    """Marca que el usuario inició el test."""
    data = _get_user_metrics(user_id) or {
        "user_id": user_id,
        "started_test": 0,
        "finished_test": 0,
        "clicks_simulator": 0,
        "score": 0,
    }
    data["started_test"] = 1
    _upsert_user_metrics(data)


def mark_test_finish(user_id: int, score: int) -> None:
    """Marca que el usuario terminó el test y guarda la puntuación."""
    data = _get_user_metrics(user_id) or {
        "user_id": user_id,
        "started_test": 0,
        "finished_test": 0,
        "clicks_simulator": 0,
        "score": 0,
    }
    data["finished_test"] = 1
    data["score"] = score
    _upsert_user_metrics(data)


def register_simulator_click(user_id: int) -> None:
    """Registra un clic hacia el simulador."""
    data = _get_user_metrics(user_id) or {
        "user_id": user_id,
        "started_test": 0,
        "finished_test": 0,
        "clicks_simulator": 0,
        "score": 0,
    }
    data["clicks_simulator"] = int(data.get("clicks_simulator") or 0) + 1
    _upsert_user_metrics(data)
