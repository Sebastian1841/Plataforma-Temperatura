"""
Paquete repositories.

Este paquete representa la capa de acceso a datos (Data Access Layer).
Su responsabilidad es interactuar directamente con la base de datos,
encapsulando consultas y evitando que el resto del sistema acceda
directamente a los modelos.
"""

# ======================
# 👤 USUARIOS
# ======================

# Funciones relacionadas con operaciones de usuarios
# Permiten listar usuarios y obtener un usuario por su username
from .user_repo import list_users, find_by_username

# ======================
# 🧩 ROLES
# ======================

# Función para obtener un rol a partir de su clave interna
from .role_repo import get_role_by_key

# ======================
# 🏢 EMPRESAS
# ======================

# Repositorio de empresas
# Centraliza las operaciones CRUD asociadas a empresas
from .empresa_repo import EmpresaRepository


# ======================
# 🌐 API PÚBLICA DEL PAQUETE
# ======================

# Define explícitamente qué elementos del paquete repositories
# pueden ser importados desde el exterior
#
# Ejemplo:
#   from repositories import list_users, get_role_by_key
__all__ = [
    # Usuarios
    "list_users",
    "find_by_username",

    # Roles
    "get_role_by_key",

    # Empresas
    "EmpresaRepository",
]
