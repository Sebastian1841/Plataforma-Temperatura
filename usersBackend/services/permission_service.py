"""
services/permission_service.py

Este servicio centraliza la lógica de AUTORIZACIÓN por permisos.

Responsabilidad:
- Determinar si un usuario tiene o no un permiso específico.
- Utiliza únicamente los permisos efectivos del usuario.

Este servicio es utilizado principalmente por:
- Middlewares (`require_permission`)
- Guards de acceso a endpoints
"""

def has_permission(user, permission: str) -> bool:
    """
    Verifica si un usuario posee un permiso efectivo específico.

    Un permiso efectivo es el resultado de:
    - Permisos base definidos por el rol del usuario
    - Permisos adicionales asignados directamente al usuario (extra_permissions)
    - Exclusión de permisos ocultos (hidden_permissions)

    La lógica final de combinación está definida en:
        User.get_effective_permissions()

    Args:
        user (User): Usuario autenticado.
        permission (str): Permiso requerido (ej: "usuarios.ver").

    Returns:
        bool: True si el usuario tiene el permiso, False en caso contrario.
    """

    # 🔐 Validación directa sobre permisos efectivos
    return permission in user.get_effective_permissions()
