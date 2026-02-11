"""
services/__init__.py

Este archivo define el punto de entrada del paquete `services`.

Su objetivo es:
- Centralizar la exposición de funciones clave de la capa service
- Evitar imports largos desde archivos internos
- Definir explícitamente el API público del paquete
"""

# ======================
# 🔐 AUTENTICACIÓN
# ======================

# Re-exporta la función principal de autenticación (login)
# Permite usar: from services import authenticate
from .auth_service import authenticate


# ======================
# 👤 USUARIOS
# ======================

# Re-exporta funciones del servicio de usuarios
# Estas funciones encapsulan la lógica de negocio relacionada con usuarios
from .user_service import get_all_users, get_user_by_username


# ======================
# 🔑 PERMISOS
# ======================

# Re-exporta la función que valida permisos a nivel de usuario
# Usada por middlewares y otros servicios
from .permission_service import has_permission


# ======================
# 🌐 API PÚBLICA DEL PAQUETE
# ======================

# Define explícitamente qué símbolos se consideran públicos
# Controla lo que se exporta cuando alguien hace:
#   from services import *
__all__ = [
    "authenticate",
    "get_all_users",
    "get_user_by_username",
    "has_permission",
]
