"""
Repositorio de roles.

Este módulo encapsula el acceso a datos relacionado con la entidad Role.
Su responsabilidad es recuperar información de roles desde la base de datos,
sin aplicar lógica de negocio.
"""

from models.role import Role


def get_role_by_key(key: str):
    """
    Obtiene un rol a partir de su clave interna.

    Este método se utiliza principalmente durante procesos
    de autenticación, autorización y asignación de roles,
    permitiendo identificar un rol de forma consistente
    mediante su clave lógica.

    Parámetros:
        key (str): clave única del rol
                   (ej: 'admin', 'tech', 'viewer', 'mantenciones')

    Retorna:
        Role | None: instancia del rol si existe,
                     o None si no se encuentra
    """
    # Consulta el modelo Role filtrando por la clave interna
    return Role.query.filter_by(key=key).first()
