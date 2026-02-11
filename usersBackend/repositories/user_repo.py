"""
Repositorio de usuarios.

Este módulo encapsula todas las operaciones de acceso a datos
relacionadas con la entidad User.

Aquí NO existe lógica de negocio:
- no se validan permisos
- no se hashean contraseñas
- no se toman decisiones de dominio

Eso corresponde a la capa de servicios.
"""

from models.user import User
from extensions import db


# ======================
# GETTERS
# ======================
def find_by_username(username: str):
    """
    Busca un usuario por su nombre de usuario.

    Args:
        username (str): Nombre de usuario único.

    Returns:
        User | None: Usuario encontrado o None si no existe.
    """
    # Consulta la tabla users filtrando por el campo username
    # Retorna la primera coincidencia encontrada
    return User.query.filter_by(username=username).first()


def find_by_id(user_id: int):
    """
    Busca un usuario por su ID.

    Implementación compatible con SQLAlchemy 2.x.

    Args:
        user_id (int): ID del usuario.

    Returns:
        User | None: Usuario encontrado o None si no existe.
    """
    # Obtiene el usuario directamente desde la sesión usando la PK
    # Evita el uso de Query.get() deprecado
    return db.session.get(User, user_id)


def list_users():
    """
    Obtiene todos los usuarios del sistema.

    Returns:
        list[User]: Lista completa de usuarios.
    """
    # Retorna todos los registros de la tabla users
    return User.query.all()


# ======================
# CREATE
# ======================
def create_user_repo(
    *,
    username: str,
    password_hash: str,
    role_id: int,
    empresa_id: int | None = None,
    nombre: str = "",
    apellido: str = "",
    email: str = "",
    telefono: str = "",
    ciudad: str = "",
    comuna: str = "",
    extra_permissions=None,
    hidden_permissions=None,
):
    """
    Inserta un nuevo usuario en la base de datos.

    ⚠️ Importante:
    - La contraseña DEBE venir previamente hasheada desde la capa service.
    - Este método no valida reglas de negocio ni permisos.
    """

    # Se crea la instancia del modelo User
    # Todos los datos deben venir validados desde capas superiores
    user = User(
        username=username,
        password_hash=password_hash,
        role_id=role_id,
        empresa_id=empresa_id,
        nombre=nombre,
        apellido=apellido,
        email=email,
        telefono=telefono,
        ciudad=ciudad,
        comuna=comuna,
        # Permisos adicionales específicos del usuario
        extra_permissions=extra_permissions or [],
        # Permisos del rol que se desean ocultar para este usuario
        hidden_permissions=hidden_permissions or [],
    )

    # Se agrega el usuario a la sesión de base de datos
    db.session.add(user)

    # Se confirman los cambios en la base de datos
    db.session.commit()

    # Se retorna la instancia del usuario creado
    return user


# ======================
# UPDATE
# ======================
def update_user_repo(user: User):
    """
    Persiste los cambios de un usuario existente.

    Se asume que el objeto `user` ya fue modificado previamente.

    Args:
        user (User): Instancia del usuario modificada.

    Returns:
        User: Usuario actualizado.
    """
    # Confirma los cambios pendientes en la sesión actual
    db.session.commit()

    # Retorna el usuario actualizado
    return user


# ======================
# DELETE
# ======================
def delete_user_repo(user: User):
    """
    Elimina un usuario de la base de datos.

    Args:
        user (User): Usuario a eliminar.

    Returns:
        bool: True si la eliminación fue exitosa.
    """
    # Marca el usuario para eliminación
    db.session.delete(user)

    # Confirma la transacción de eliminación
    db.session.commit()

    # Indica que la operación se realizó correctamente
    return True
