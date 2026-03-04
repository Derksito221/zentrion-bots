# -*- coding: utf-8 -*-
"""Mensajes del bot Zentrion."""

WELCOME = """Bienvenido a Zentrion Digital.
Te ayudamos a detectar estafas y ataques digitales antes de que te afecten.

En menos de 2 minutos sabrás tu nivel de vulnerabilidad y qué mejorar.

Pulsa en «Hacer mi test de vulnerabilidad» para empezar."""

# Test de vulnerabilidad
QUESTION_1 = """1. Recibes un mensaje urgente del banco solicitando verificación inmediata. ¿Qué haces?"""

QUESTION_2 = """2. Un familiar te pide un código por WhatsApp porque cambió de número."""

QUESTION_3 = """3. Recibes una llamada diciendo que tu cuenta será bloqueada."""

# Opciones por pregunta (segura=+1, dudosa=0, peligrosa=0)
OPTIONS_1 = [
    ("Ignoro y verifico en la app oficial", 1),
    ("Respondo preguntando más detalles", 0),
    ("Envío los datos que me piden", 0),
]
OPTIONS_2 = [
    ("Llamo al familiar por otro medio para confirmar", 1),
    ("Le pregunto algo que solo él sabría", 0),
    ("Le envío el código de inmediato", 0),
]
OPTIONS_3 = [
    ("Cuelgo y contacto al banco por canales oficiales", 1),
    ("Escucho para ver qué información piden", 0),
    ("Sigo las instrucciones de la llamada", 0),
]

RESULT_TEMPLATE = """Resultado: {nivel}.
Recomendación: Practica con el simulador completo en la web oficial."""

SIMULATOR_URL = "https://zentrion-digital.netlify.app"

# Aprender gratis
EDUCATION_TIPS = """📚 Aprender gratis - 3 consejos anti-estafa:

1. Nunca compartas códigos de verificación.
2. Ningún banco pide datos por WhatsApp.
3. Verifica siempre desde la app oficial."""

# Casos reales
CASES_REAL = """⚠️ Casos reales - 3 escenarios:

• Falso banco
• Falso familiar
• Código de verificación"""

# Premium
PREMIUM_MSG = """Próximamente acceso a entrenamientos avanzados.
Aún no disponible."""
