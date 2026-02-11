from extensions import db
from werkzeug.security import check_password_hash


class User(db.Model):
    """
    Modelo User.

    Representa a un usuario del sistema.
    Un usuario pertenece opcionalmente a una empresa,
    tiene un rol asociado y puede contar con permisos
    personalizados adicionales o restricciones específicas.
    """

    # Nombre de la tabla en la base de datos
    __tablename__ = "users"

    # ======================
    # IDENTIDAD
    # ======================

    # Identificador único del usuario
    id = db.Column(db.Integer, primary_key=True)

    # ======================
    # CREDENCIALES
    # ======================

    # Nombre de usuario utilizado para autenticación
    username = db.Column(db.String(80), unique=True, nullable=False)

    # Hash de la contraseña del usuario
    # Nunca se almacena la contraseña en texto plano
    password_hash = db.Column(db.String(255), nullable=False)

    # ======================
    # DATOS PERSONALES
    # ======================

    # Nombre del usuario
    nombre = db.Column(db.String(100), nullable=False)

    # Apellido del usuario
    apellido = db.Column(db.String(100), nullable=False)

    # Correo electrónico del usuario (único)
    email = db.Column(db.String(120), unique=True, nullable=False)

    # Teléfono de contacto (opcional)
    telefono = db.Column(db.String(30))

    # Ciudad de residencia
    ciudad = db.Column(db.String(100))

    # Comuna de residencia
    comuna = db.Column(db.String(100))

    # ======================
    # ORGANIZACIÓN
    # ======================

    # Clave foránea hacia empresa
    # Puede ser NULL en el caso de usuarios administradores globales
    empresa_id = db.Column(db.Integer, db.ForeignKey("empresas.id"), nullable=True)

    # ======================
    # ROL
    # ======================

    # Clave foránea hacia el rol del usuario
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)

    # Relación con el modelo Role
    # Permite acceder al rol mediante user.role
    role = db.relationship("Role", backref="users")

    # ======================
    # PERMISOS POR USUARIO
    # ======================

    # Permisos adicionales específicos para este usuario
    # Se suman a los permisos base del rol
    extra_permissions = db.Column(db.JSON, default=list)

    # Permisos ocultos para este usuario
    # Permiten revocar permisos heredados del rol
    hidden_permissions = db.Column(db.JSON, default=list)

    # ======================
    # MÉTODOS
    # ======================

    def check_password(self, password: str) -> bool:
        """
        Verifica si la contraseña entregada coincide
        con el hash almacenado en la base de datos.

        Parámetros:
            password (str): contraseña en texto plano

        Retorna:
            bool: True si la contraseña es válida, False en caso contrario
        """
        return check_password_hash(self.password_hash, password)

    def get_effective_permissions(self):
        """
        Calcula los permisos efectivos del usuario.

        - Toma los permisos base del rol
        - Agrega permisos adicionales del usuario
        - Elimina permisos explícitamente ocultos

        Retorna:
            list: lista final de permisos efectivos
        """
        role_perms = set(self.role.permissions or [])
        extra = set(self.extra_permissions or [])
        hidden = set(self.hidden_permissions or [])

        # Unión de permisos del rol + permisos extra,
        # excluyendo los permisos ocultos
        return list((role_perms | extra) - hidden)

    def to_dict(self):
        """
        Convierte el usuario a un diccionario serializable.

        Se utiliza para respuestas JSON de la API,
        exponiendo únicamente información relevante
        y evitando datos sensibles como el hash de contraseña.
        """
        return {
            "id": self.id,
            "username": self.username,
            "nombre": self.nombre,
            "apellido": self.apellido,
            "email": self.email,
            "telefono": self.telefono,
            "ciudad": self.ciudad,
            "comuna": self.comuna,
            # Información de la empresa asociada (si existe)
            "empresa": self.empresa.to_dict() if self.empresa else None,
            # Información del rol del usuario
            "role": (
                {
                    "key": self.role.key,
                    "permissions": self.role.permissions,
                }
                if self.role
                else None
            ),
            # Permisos personalizados del usuario
            "extra_permissions": self.extra_permissions or [],
            "hidden_permissions": self.hidden_permissions or [],
        }
