# -*- coding: utf-8 -*-
"""Cliente Supabase vía REST API."""

import os
from typing import Any, Dict, List, Optional

import requests

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")


def _base_url() -> str:
    if not SUPABASE_URL:
        raise RuntimeError("SUPABASE_URL no está configurada")
    return f"{SUPABASE_URL}/rest/v1"


def _headers(prefer: Optional[str] = None) -> Dict[str, str]:
    if not SUPABASE_KEY:
        raise RuntimeError("SUPABASE_KEY no está configurada")
    headers: Dict[str, str] = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }
    if prefer:
        headers["Prefer"] = prefer
    return headers


def _build_query(filters: Dict[str, Any]) -> str:
    """Construye query string para filtros Supabase (col=eq.val)."""
    parts = []
    for col, val in filters.items():
        parts.append(f"{col}=eq.{val}")
    return "&".join(parts) if parts else ""


def supabase_insert(table: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Inserta una fila en la tabla y devuelve la representación."""
    response = requests.post(
        f"{_base_url()}/{table}",
        headers=_headers("return=representation"),
        json=data,
        timeout=10,
    )
    response.raise_for_status()
    rows: List[Dict[str, Any]] = response.json()
    return rows[0] if rows else data


def supabase_update(
    table: str, data: Dict[str, Any], match_id: int
) -> Dict[str, Any]:
    """Actualiza filas donde id=eq.match_id y devuelve la representación."""
    response = requests.patch(
        f"{_base_url()}/{table}?id=eq.{match_id}",
        headers=_headers("return=representation"),
        json=data,
        timeout=10,
    )
    response.raise_for_status()
    rows: List[Dict[str, Any]] = response.json()
    return rows[0] if rows else data


def supabase_select(table: str, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Selecciona filas de la tabla según los filtros."""
    query = _build_query(filters)
    url = f"{_base_url()}/{table}"
    if query:
        url = f"{url}?{query}"
    response = requests.get(
        url,
        headers=_headers(),
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def supabase_upsert(table: str, data: Dict[str, Any]) -> None:
    """Inserta o actualiza por conflicto (merge-duplicates). Requiere unique en la tabla."""
    requests.post(
        f"{_base_url()}/{table}",
        headers=_headers("resolution=merge-duplicates"),
        json=data,
        timeout=10,
    ).raise_for_status()
