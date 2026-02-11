"""
services/user_service.py

Capa de servicio para la gestión de usuarios.

Responsabilidades:
- Validar reglas de negocio
- Normalizar datos provenientes del frontend
- Orquestar repositorios
- Aplicar restricciones de seguridad (ej: no auto-eliminación)

⚠️ Este módulo NO accede directamente a la base de datos,
solo utiliza repositorios.
"""

from flask import g

# Repositorios de usuarios
from repositories.user_repo import (
    list_users,
    find_by_username,
    find_by_id,
    create_user_repo,
    update_user_repo,
    delete_user_repo,
)

# Repositorio de roles
from repositories.role_repo import get_role_by_key

# Utilidad para generar hash seguro de contraseñas
from werkzeug.security import generate_password_hash


# ======================
# GETTERS
# ======================
def get_all_users():
    """
    Retorna todos los usuarios del sistema.

    Usado por:
    - Vista de administración de usuarios
    """
    # Delegación directa al repositorio
    return list_users()


def get_user_by_username(username: str):
    """
    Obtiene un usuario por su username.

    Usado principalmente para:
    - Autenticación
    - Validaciones
    """
    # Búsqueda delegada al repositorio
    return find_by_username(username)


# ======================
# CREATE USER
# ======================
def create_user(data: dict):
    """
    Crea un nuevo usuario en el sistema.

    Flujo:
    1. Extrae y normaliza datos
    2. Valida reglas de negocio
    3. Hashea contraseña
    4. Persiste el usuario vía repositorio
    """

    # ======================
    # DATOS DE ACCESO
    # ======================

    # Credenciales básicas
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    role_key = data.get("role_key", "").strip()

    # ======================
    # DATOS PERSONALES
    # ======================

    # Información personal del usuario
    nombre = data.get("nombre", "").strip()
    apellido = data.get("apellido", "").strip()
    email = data.get("email", "").strip()
    telefono = data.get("telefono", "").strip()
    ciudad = data.get("ciudad", "").strip()
    comuna = data.get("comuna", "").strip()

    # ======================
    # ORGANIZACIÓN
    # ======================

    # Empresa asociada al usuario
    empresa_id = data.get("empresa_id")

    # ======================
    # PERMISOS POR USUARIO
    # ======================

    # 🔥 Normalización crítica para evitar errores de tipo
    extra_permissions = data.get("extra_permissions", [])
    hidden_permissions = data.get("hidden_permissions", [])

    # Asegura que siempre sean listas
    if not isinstance(extra_permissions, list):
        extra_permissions = []

    if not isinstance(hidden_permissions, list):
        hidden_permissions = []

    # ======================
    # VALIDACIONES
    # ======================

    # Validación de datos mínimos de acceso
    if not username or not password or not role_key:
        raise ValueError("Datos de acceso incompletos")

    # Validación de datos personales obligatorios
    if not nombre or not apellido or not email:
        raise ValueError("Datos personales incompletos")

    # Validación de empresa asociada
    if empresa_id is None:
        raise ValueError("Empresa no seleccionada")

    # Validación de unicidad de username
    if find_by_username(username):
        raise ValueError("El usuario ya existe")

    # Validación de rol existente
    role = get_role_by_key(role_key)
    if not role:
        raise ValueError("Rol inválido")

    # ======================
    # SEGURIDAD
    # ======================

    # Genera el hash seguro de la contraseña
    password_hash = generate_password_hash(password)

    # ======================
    # PERSISTENCIA
    # ======================

    # Delegación completa al repositorio
    return create_user_repo(
        username=username,
        password_hash=password_hash,
        role_id=role.id,
        empresa_id=empresa_id,
        nombre=nombre,
        apellido=apellido,
        email=email,
        telefono=telefono,
        ciudad=ciudad,
        comuna=comuna,
        extra_permissions=extra_permissions,
        hidden_permissions=hidden_permissions,
    )


# ======================
# UPDATE USER
# ======================
def update_user(user_id: int, data: dict):
    """
    Actualiza un usuario existente.

    Reglas:
    - El email debe ser único
    - La contraseña solo se actualiza si viene informada
    - El rol debe existir
    - Los permisos se normalizan siempre
    """

    # Obtiene el usuario a modificar
    user = find_by_id(user_id)
    if not user:
        raise ValueError("Usuario no encontrado")

    # ======================
    # DATOS CLAVE
    # ======================

    # Campos sensibles
    role_key = data.get("role_key")
    password = data.get("password")
    empresa_id = data.get("empresa_id")

    # ======================
    # EMAIL (único)
    # ======================

    # Normaliza el email
    email = data.get("email", user.email).strip()

    # Verifica unicidad solo si el email cambia
    if email != user.email:
        existing = list(filter(lambda u: u.email == email, list_users()))
        if existing:
            raise ValueError("El email ya está en uso")

    # ======================
    # DATOS PERSONALES
    # ======================

    # Actualiza datos personales
    user.nombre = data.get("nombre", user.nombre)
    user.apellido = data.get("apellido", user.apellido)
    user.email = email
    user.telefono = data.get("telefono", user.telefono)
    user.ciudad = data.get("ciudad", user.ciudad)
    user.comuna = data.get("comuna", user.comuna)

    # ======================
    # ORGANIZACIÓN
    # ======================

    # Actualiza empresa solo si viene informada
    if empresa_id is not None:
        user.empresa_id = empresa_id

    # ======================
    # SEGURIDAD
    # ======================

    # Actualiza contraseña solo si viene informada
    if password:
        user.password_hash = generate_password_hash(password)

    # ======================
    # ROL
    # ======================

    # Actualiza rol solo si viene informado
    if role_key:
        role = get_role_by_key(role_key)
        if not role:
            raise ValueError("Rol inválido")
        user.role_id = role.id

    # ======================
    # PERMISOS POR USUARIO
    # ======================

    # 🔥 Normalización obligatoria también en update
    extra_permissions = data.get("extra_permissions", user.extra_permissions)
    hidden_permissions = data.get("hidden_permissions", user.hidden_permissions)

    if not isinstance(extra_permissions, list):
        extra_permissions = user.extra_permissions

    if not isinstance(hidden_permissions, list):
        hidden_permissions = user.hidden_permissions

    # Asignación final de permisos
    user.extra_permissions = extra_permissions
    user.hidden_permissions = hidden_permissions

    # ======================
    # PERSISTENCIA
    # ======================

    # Confirma los cambios vía repositorio
    return update_user_repo(user)


# ======================
# DELETE USER
# ======================
def delete_user(user_id: int):
    """
    Elimina un usuario del sistema.

    Restricción crítica:
    🚫 Un usuario NO puede eliminarse a sí mismo
    """

    # Obtiene el usuario a eliminar
    user = find_by_id(user_id)
    if not user:
        raise ValueError("Usuario no encontrado")

    # Verifica que exista un usuario autenticado en el contexto
    if not hasattr(g, "current_user"):
        raise ValueError("Usuario no autenticado")

    # Previene la auto-eliminación
    if g.current_user.id == user.id:
        raise ValueError("No puedes eliminar tu propio usuario")

    # Delegación de la eliminación al repositorio
    delete_user_repo(user)
