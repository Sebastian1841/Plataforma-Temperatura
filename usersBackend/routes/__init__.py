"""
Inicialización del paquete de rutas (Blueprints).

Centraliza la importación de los Blueprints principales
para evitar imports circulares y mantener una estructura clara
y ordenada de las rutas del backend.
"""

# ======================
# 🔐 AUTENTICACIÓN
# ======================

# Blueprint encargado de las rutas de autenticación
# (login, validación de credenciales, etc.)
from .auth import auth_bp

# ======================
# 👤 USUARIOS
# ======================

# Blueprint encargado de las rutas relacionadas con usuarios
# (crear, listar, actualizar, eliminar)
from .users import users_bp

# ======================
# 🏢 EMPRESAS
# ======================

# Blueprint encargado de las rutas relacionadas con empresas
# (gestión de clientes, activación, desactivación, etc.)
from .empresas import empresas_bp


# ======================
# 🌐 API PÚBLICA DEL PAQUETE
# ======================

# Define explícitamente qué Blueprints pueden ser importados
# desde el exterior del paquete routes
#
# Ejemplo:
#   from routes import users_bp
__all__ = [
    "auth_bp",
    "users_bp",
    "empresas_bp",
]
