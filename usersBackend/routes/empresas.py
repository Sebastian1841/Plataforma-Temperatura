"""
Rutas del módulo Empresas.

Responsabilidades:
- Exponer endpoints HTTP relacionados con empresas
- Delegar lógica de negocio a EmpresaService
- Aplicar autenticación y permisos
"""

from flask import Blueprint, jsonify, request, g

# Middleware de autorización basado en permisos
from middlewares.auth_middleware import require_permission

# Servicio que contiene la lógica de negocio de empresas
from services.empresa_service import EmpresaService

# DB para commits en rutas que actualizan/eliminan
from extensions import db


# =========================
# 🏢 BLUEPRINT EMPRESAS
# =========================

# Blueprint del módulo empresas
# Se registra bajo el prefijo /empresas
empresas_bp = Blueprint("empresas", __name__, url_prefix="/empresas")


# =========================
# 🧼 HELPERS (SANITIZACIÓN)
# =========================
def sanitize_numeric_tag(value):
    """
    Sanitiza un tag para que sea solo numérico.

    - Convierte a string
    - Elimina espacios
    - Elimina cualquier caracter que no sea dígito
    - Si queda vacío retorna "" (caller decide qué hacer)
    """
    if value is None:
        return ""
    s = str(value).strip()
    s = "".join([c for c in s if c.isdigit()])
    return s


# =========================
# 📋 LISTAR EMPRESAS
# =========================
@empresas_bp.get("/")
@require_permission("empresas.ver")
def listar_empresas():
    """
    Lista empresas visibles para el usuario autenticado.

    Regla:
    - Solo administradores deberían acceder a este endpoint
    """

    # Usuario autenticado expuesto por el middleware
    current_user = g.current_user

    # Delegación de la lógica al service
    empresas = EmpresaService.listar_empresas(current_user)

    # Serializa las empresas y retorna la respuesta HTTP
    return jsonify([e.to_dict() for e in empresas]), 200


# =========================
# 🔎 OBTENER EMPRESA POR ID
# =========================
@empresas_bp.get("/<int:empresa_id>")
@require_permission("empresas.ver")
def obtener_empresa(empresa_id):
    """
    Obtiene una empresa específica por ID.
    """

    # Usuario autenticado
    current_user = g.current_user

    # Obtiene la empresa validando visibilidad/permisos en el service
    empresa = EmpresaService.obtener_empresa_por_id(empresa_id, current_user)

    # Si no existe o no es visible para el usuario
    if not empresa:
        return jsonify({"error": "Empresa no encontrada"}), 404

    # Retorna la empresa serializada
    return jsonify(empresa.to_dict()), 200


# =========================
# 🔎 OBTENER EMPRESA POR TAG (OPCIONAL)
# =========================
@empresas_bp.get("/tag/<tag>")
@require_permission("empresas.ver")
def obtener_empresa_por_tag(tag):
    """
    Obtiene una empresa específica por TAG numérico.

    Útil si el frontend necesita resolver una empresa desde el tag.
    """
    current_user = g.current_user

    # Sanitiza tag (por si viene con basura)
    tag = sanitize_numeric_tag(tag)

    if not tag:
        return jsonify({"error": "Tag inválido"}), 400

    empresa = EmpresaService.obtener_empresa_por_tag(tag, current_user)

    if not empresa:
        return jsonify({"error": "Empresa no encontrada"}), 404

    return jsonify(empresa.to_dict()), 200


# =========================
# ➕ CREAR EMPRESA
# =========================
@empresas_bp.post("/")
@require_permission("empresas.crear")
def crear_empresa():
    """
    Crea una nueva empresa.
    Solo permitido para administradores.
    """

    # Usuario autenticado
    current_user = g.current_user

    # Obtiene los datos enviados en el body
    data = request.get_json() or {}

    # ✅ Sanitiza tag (solo números)
    # Si el modelo ya lo exige como required, acá validamos antes de llegar al service
    data["tag"] = sanitize_numeric_tag(data.get("tag"))

    if not data["tag"]:
        return (
            jsonify({"error": "El tag es obligatorio y debe contener solo números"}),
            400,
        )

    # Delegación de la creación al service
    # (idealmente el service valida duplicados y permisos)
    empresa = EmpresaService.crear_empresa(data, current_user)

    # Retorna la empresa creada
    return jsonify(empresa.to_dict()), 201


# =========================
# ✏️ EDITAR EMPRESA
# =========================
@empresas_bp.put("/<int:empresa_id>")
@require_permission("empresas.editar")
def editar_empresa(empresa_id):
    """
    Edita una empresa existente.
    """

    # Usuario autenticado
    current_user = g.current_user

    # Datos a actualizar
    data = request.get_json() or {}

    # Obtiene la empresa validando permisos y visibilidad
    empresa = EmpresaService.obtener_empresa_por_id(empresa_id, current_user)
    if not empresa:
        return jsonify({"error": "Empresa no encontrada"}), 404

    # ✅ Bloqueo defensivo:
    # Si antes existía app_id y ahora se eliminó del modelo,
    # evitamos que el cliente intente mandarlo igual.
    if "app_id" in data:
        data.pop("app_id", None)

    # ✅ Sanitiza tag si viene en la edición
    if "tag" in data:
        data["tag"] = sanitize_numeric_tag(data.get("tag"))
        if not data["tag"]:
            return jsonify({"error": "El tag debe contener solo números"}), 400

    # Actualiza dinámicamente solo los atributos existentes en el modelo
    for key, value in data.items():
        if hasattr(empresa, key):
            setattr(empresa, key, value)

    # Confirma los cambios en la base de datos
    db.session.commit()

    # Retorna la empresa actualizada
    return jsonify(empresa.to_dict()), 200


# =========================
# 🗑 ELIMINAR EMPRESA
# =========================
@empresas_bp.delete("/<int:empresa_id>")
@require_permission("empresas.eliminar")
def eliminar_empresa(empresa_id):
    """
    Elimina una empresa.
    """

    # Usuario autenticado
    current_user = g.current_user

    # Obtiene la empresa validando permisos
    empresa = EmpresaService.obtener_empresa_por_id(empresa_id, current_user)
    if not empresa:
        return jsonify({"error": "Empresa no encontrada"}), 404

    # Elimina la empresa de la base de datos
    db.session.delete(empresa)
    db.session.commit()

    # Retorna confirmación de eliminación
    return jsonify({"message": "Empresa eliminada correctamente"}), 200
