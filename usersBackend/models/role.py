"""
Modelo Role.

Representa un rol del sistema.
Un rol define un conjunto base de permisos que serán heredados
por los usuarios asociados a él.
"""

from extensions import db


class Role(db.Model):
    """
    Modelo Role.

    Define los roles del sistema (por ejemplo: admin, viewer, técnico),
    los cuales agrupan permisos base que determinan el acceso
    a las distintas funcionalidades del backend.
    """

    # Nombre de la tabla en la base de datos
    __tablename__ = "roles"

    # ======================
    # IDENTIDAD
    # ======================

    # Identificador único del rol
    id = db.Column(db.Integer, primary_key=True)

    # Clave interna del rol
    # Se utiliza a nivel lógico y de configuración (ej: "admin", "viewer")
    key = db.Column(db.String(50), unique=True, nullable=False)

    # Nombre legible del rol
    # Se utiliza principalmente en la interfaz de usuario
    name = db.Column(db.String(100), nullable=False)

    # Lista de permisos base asociados al rol
    # Se almacena como JSON para permitir una estructura flexible
    permissions = db.Column(db.JSON, nullable=False, default=list)

    # ======================
    # MÉTODOS
    # ======================

    def has_permission(self, permission: str) -> bool:
        """
        Verifica si el rol posee un permiso específico.

        Parámetros:
            permission (str): permiso a evaluar

        Retorna:
            bool: True si el permiso está presente, False en caso contrario
        """
        return permission in (self.permissions or [])

    def __repr__(self):
        """
        Representación textual del rol.

        Útil para depuración y logs del sistema.
        """
        return f"<Role {self.key}>"
