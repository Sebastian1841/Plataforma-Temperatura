"""
Paquete models.

Este paquete contiene las entidades principales del dominio,
las cuales representan la estructura de datos del sistema
y su correspondencia con la base de datos.

Cada modelo define una tabla y sus relaciones asociadas.
"""

# =========================
# 📦 MODELOS PRINCIPALES
# =========================

# Modelo de usuario del sistema
# Representa a los usuarios que pueden autenticarse y operar en la plataforma
from .user import User

# Modelo de rol
# Define los roles del sistema y sus permisos asociados
from .role import Role

# Modelo de empresa
# Representa a las empresas o clientes gestionados por la plataforma
from .empresa import Empresa


# =========================
# 🌐 API PÚBLICA DEL PAQUETE
# =========================

# Define explícitamente qué modelos pueden ser importados desde el exterior
# Ejemplo:
#   from models import User, Role, Empresa
__all__ = [
    "User",
    "Role",
    "Empresa"
]
