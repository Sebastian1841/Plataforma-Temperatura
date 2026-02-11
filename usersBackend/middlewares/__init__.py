"""
Módulo middlewares.

Este archivo define qué elementos del paquete `middlewares`
están disponibles para ser importados desde el exterior.

Se utiliza para exponer explícitamente los middlewares públicos
y evitar imports directos a archivos internos.
"""

# Importa el decorador require_permission desde el middleware de autenticación
from .auth_middleware import require_permission

# Define la API pública del paquete middlewares.
# Solo los elementos listados aquí podrán importarse usando:
# `from middlewares import require_permission`
__all__ = ["require_permission"]
