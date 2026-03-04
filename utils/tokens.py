# -*- coding: utf-8 -*-
"""Utilidad para generar tokens de acceso Premium."""

import random
import string


def generate_access_token() -> str:
    """Genera un token con formato ZENT-XXXX-XXXX (A-Z + 0-9)."""
    chars = string.ascii_uppercase + string.digits
    block1 = "".join(random.choices(chars, k=4))
    block2 = "".join(random.choices(chars, k=4))
    return f"ZENT-{block1}-{block2}"
