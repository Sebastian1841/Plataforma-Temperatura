"""
Rutas de gestión de usuarios.

Este módulo define los endpoints HTTP relacionados con:
- obtención del usuario autenticado (/me)
- listado de usuarios
- creación, edición y eliminación de usuarios

Toda la lógica de negocio se delega a services.user_service.
Este archivo se encarga exclusivamente de:
- validación HTTP
- permisos
- serialización de respuestas
"""

from flask import Blueprint, jsonify, request, g

# Middlewares de autenticación y autorización
from middlewares.auth_middleware import require_permission, require_auth

# Servicios de negocio relacionados con usuarios
from services.user_service import (
    get_all_users,
    create_user,
    update_user,
    delete_user,
)


# =========================
# 👤 BLUEPRINT USUARIOS
# =========================

# Blueprint del módulo de usuarios
# Normalmente se registra bajo /api/users
users_bp = Blueprint("users", __name__)


# ======================================================
# 👤 USUARIO AUTENTICADO
# Endpoint usado por:
# - sidebar
# - guards de frontend
# - carga de sesión inicial
# ======================================================
@users_bp.route("/me", methods=["GET"])
@require_auth
def get_me():
    """
    Retorna la información completa del usuario autenticado.

    Este endpoint NO requiere permiso específico,
    solo autenticación válida.
    """

    # Usuario autenticado expuesto por el middleware
    user = g.current_user

    # Se retorna información detallada del usuario
    # incluyendo rol y permisos efectivos
    return (
        jsonify(
            {
                # 🔑 IDENTIDAD
                "id": user.id,
                "username": user.username,
                # 👤 DATOS PERSONALES
                "nombre": user.nombre,
                "apellido": user.apellido,
                "email": user.email,
                "telefono": user.telefono,
                "ciudad": user.ciudad,
                "comuna": user.comuna,
                # 🏢 ORGANIZACIÓN
                "empresa_id": user.empresa_id,
                # 🔐 ROL ASIGNADO
                "role": (
                    {"key": user.role.key, "permissions": user.role.permissions}
                    if user.role
                    else None
                ),
                # 🔥 PERMISOS PERSONALIZADOS
                # Permisos adicionales y ocultos a nivel usuario
                "extra_permissions": user.extra_permissions or [],
                "hidden_permissions": user.hidden_permissions or [],
                # ✅ PERMISOS EFECTIVOS
                # (rol + extra - hidden)
                "permissions": user.get_effective_permissions(),
            }
        ),
        200,
    )


# ======================================================
# 📋 LISTAR USUARIOS
# Permiso requerido: usuarios.ver
# ======================================================
@users_bp.route("", methods=["GET", "OPTIONS"])
@require_permission("usuarios.ver")
def get_users():
    """
    Retorna el listado completo de usuarios.

    Utilizado por la vista de administración de usuarios.
    """

    # Soporte para preflight CORS
    if request.method == "OPTIONS":
        return "", 200

    # Obtiene todos los usuarios desde la capa de servicios
    users = get_all_users()

    # Serializa los usuarios para la respuesta HTTP
    return jsonify([u.to_dict() for u in users]), 200


# ======================================================
# ➕ CREAR USUARIO
# Permiso requerido: usuarios.crear
# ======================================================
@users_bp.route("", methods=["POST", "OPTIONS"])
@require_permission("usuarios.crear")
def create_user_route():
    """
    Crea un nuevo usuario en el sistema.

    Espera un JSON con:
    - credenciales
    - datos personales
    - rol
    - permisos extra / ocultos (opcional)
    """

    # Soporte para preflight CORS
    if request.method == "OPTIONS":
        return "", 200

    # Obtiene el payload enviado por el frontend
    data = request.get_json()
    if not data:
        return jsonify({"error": "Payload inválido"}), 400

    try:
        # Delegación de la creación del usuario al service
        user = create_user(data)

        # Retorna el usuario creado
        return jsonify(user.to_dict()), 201

    except ValueError as e:
        # Errores de validación de negocio
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        # Error no controlado
        print("ERROR CREATE USER:", e)
        return jsonify({"error": "Error interno del servidor"}), 500


# ======================================================
# ✏️ EDITAR USUARIO
# Permiso requerido: usuarios.editar
# ======================================================
@users_bp.route("/<int:user_id>", methods=["PUT", "OPTIONS"])
@require_permission("usuarios.editar")
def update_user_route(user_id):
    """
    Actualiza un usuario existente.

    user_id se obtiene desde la URL.
    """

    # Soporte para preflight CORS
    if request.method == "OPTIONS":
        return "", 200

    # Obtiene los datos a actualizar
    data = request.get_json()
    if not data:
        return jsonify({"error": "Payload inválido"}), 400

    try:
        # Delegación de la actualización al service
        user = update_user(user_id, data)

        # Retorna el usuario actualizado
        return jsonify(user.to_dict()), 200

    except ValueError as e:
        # Errores de validación de negocio
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        # Error no controlado
        print("ERROR UPDATE USER:", e)
        return jsonify({"error": "Error interno del servidor"}), 500


# ======================================================
# ❌ ELIMINAR USUARIO
# Permiso requerido: usuarios.eliminar
# ======================================================
@users_bp.route("/<int:user_id>", methods=["DELETE", "OPTIONS"])
@require_permission("usuarios.eliminar")
def delete_user_route(user_id):
    """
    Elimina un usuario del sistema.

    Restricción típica:
    - solo administradores
    """

    # Soporte para preflight CORS
    if request.method == "OPTIONS":
        return "", 200

    try:
        # Delegación de la eliminación al service
        delete_user(user_id)

        # Retorna confirmación de eliminación
        return jsonify({"ok": True}), 200

    except ValueError as e:
        # Ejemplo: intento de eliminar usuario no permitido
        return jsonify({"error": str(e)}), 403

    except Exception as e:
        # Error no controlado
        print("ERROR DELETE USER:", e)
        return jsonify({"error": "Error interno del servidor"}), 500
