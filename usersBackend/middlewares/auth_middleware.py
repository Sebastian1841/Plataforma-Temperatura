"""
Middleware de autenticación y autorización.

Este módulo define decoradores que se aplican sobre las rutas del backend
para validar la identidad del usuario y controlar el acceso mediante permisos.
"""

from functools import wraps
from flask import request, jsonify, g

# Repositorio encargado de obtener usuarios desde la base de datos
# Se utiliza para validar que el usuario exista en el sistema
from repositories.user_repo import find_by_username

# Servicio encargado de evaluar permisos de un usuario
# Centraliza la lógica de autorización del sistema
from services.permission_service import has_permission


# =========================
# 🔐 AUTENTICACIÓN SIMPLE
# =========================
def require_auth(fn):
    """
    Decorador de autenticación básica.

    - Verifica que exista el header `X-User`
    - Comprueba que el usuario exista en la base de datos
    - Expone el usuario autenticado en `g.current_user`

    No valida permisos, solo identidad.
    """

    # Preserva el nombre y metadatos de la función original
    @wraps(fn)
    def wrapper(*args, **kwargs):

        # Permite solicitudes OPTIONS (necesarias para CORS preflight)
        # Evita bloquear solicitudes automáticas del navegador
        if request.method == "OPTIONS":
            return "", 200

        # Obtiene el nombre de usuario desde el header personalizado
        # Este header es enviado por el frontend en cada request protegida
        username = request.headers.get("X-User")

        # Si el header no está presente, el usuario no está autenticado
        if not username:
            return jsonify({"error": "No autenticado"}), 401

        # Busca el usuario en la base de datos usando el repositorio
        # Esto valida que el usuario realmente exista en el sistema
        user = find_by_username(username)

        # Si no se encuentra el usuario, se rechaza la solicitud
        if not user:
            return jsonify({"error": "No autenticado"}), 401

        # Guarda el usuario autenticado en el contexto global de Flask
        # `g` permite compartir datos durante el ciclo de vida de la request
        g.current_user = user

        # Continúa con la ejecución normal del endpoint decorado
        return fn(*args, **kwargs)

    # Retorna la función decorada
    return wrapper


# =========================
# 🔐 AUTORIZACIÓN (AUTH + PERMISO)
# =========================
def require_permission(permission: str):
    """
    Decorador de autorización.

    Valida:
    - que el usuario esté autenticado
    - que el usuario posea el permiso requerido

    Parámetro:
        permission (str): permiso necesario para acceder al endpoint
    """

    # Decorador externo que recibe el permiso requerido
    def decorator(fn):

        # Preserva el nombre y metadatos de la función original
        @wraps(fn)
        def wrapper(*args, **kwargs):

            # Permite solicitudes OPTIONS (CORS preflight)
            # Necesario para que el navegador valide CORS correctamente
            if request.method == "OPTIONS":
                return "", 200

            # Obtiene el nombre de usuario desde el header personalizado
            username = request.headers.get("X-User")

            # Si no se envía el header, no existe autenticación
            if not username:
                return jsonify({"error": "No autenticado"}), 401

            # Busca el usuario en la base de datos
            # Se reutiliza el mismo mecanismo de autenticación
            user = find_by_username(username)

            # Si el usuario no existe, se rechaza el acceso
            if not user:
                return jsonify({"error": "No autenticado"}), 401

            # Expone el usuario autenticado en el contexto global de Flask
            # Permite que el endpoint acceda a `g.current_user`
            g.current_user = user

            # Verifica si el usuario posee el permiso requerido
            # La lógica de permisos está centralizada en el servicio correspondiente
            if not has_permission(user, permission):
                return jsonify({"error": "No autorizado"}), 403

            # Si pasa autenticación y autorización, ejecuta el endpoint
            return fn(*args, **kwargs)

        # Retorna la función decorada con validación de permisos
        return wrapper

    # Retorna el decorador configurado con el permiso solicitado
    return decorator
