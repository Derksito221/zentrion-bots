# -*- coding: utf-8 -*-
"""Sistema de puntuación del test de vulnerabilidad."""

def get_result_level(score: int) -> str:
    """
    Convierte la puntuación en nivel de riesgo.
    0 puntos → Alto Riesgo
    1-2 puntos → Intermedio
    3 puntos → Seguro
    """
    if score == 0:
        return "Alto Riesgo"
    if score <= 2:
        return "Intermedio"
    return "Seguro"
