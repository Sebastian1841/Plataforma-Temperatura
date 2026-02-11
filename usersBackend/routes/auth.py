"""
Rutas de autenticación.

Este módulo define los endpoints relacionados con el proceso de login.
No contiene lógica de negocio: delega la autenticación al auth_service
y se limita a manejar la capa HTTP (request / response).
"""

from flask import Blueprint, request, jsonify

# Servicio encargado de la lógica de autenticación
# (validación de credenciales, obtención del usuario, etc.)
from services.auth_service import authenticate


# ======================
# 🔐 BLUEPRINT AUTH
# ======================

# Blueprint de autenticación
# Normalmente se registra bajo la ruta base /api/auth
auth_bp = Blueprint("auth", __name__)


# ======================
# 🔑 LOGIN
# ======================
@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Endpoint de inicio de sesión.

    Espera un JSON con:
    {
        "username": str,
        "password": str
    }

    Flujo:
    1. Extrae credenciales desde el body.
    2. Llama al servicio de autenticación.
    3. Si falla → 401.
    4. Si es exitoso → retorna datos del usuario + permisos efectivos.
    """

    # Obtiene el body de la request como JSON
    # Si no viene contenido, se usa un diccionario vacío
    data = request.json or {}

    # Delegación de la autenticación al servicio
    # El service se encarga de validar credenciales
    user = authenticate(
        data.get("username"),
        data.get("password")
    )

    # Si el servicio no retorna un usuario,
    # las credenciales son inválidas
    if not user:
        return jsonify({"error": "Credenciales inválidas"}), 401

    # Si la autenticación es exitosa,
    # se retorna la información serializada del usuario
    # junto con sus permisos efectivos
    return jsonify({
        "user": user.to_dict(),
        "permissions": user.get_effective_permissions()
    })
