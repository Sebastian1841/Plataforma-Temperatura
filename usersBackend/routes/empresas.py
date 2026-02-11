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


# =========================
# 🏢 BLUEPRINT EMPRESAS
# =========================

# Blueprint del módulo empresas
# Se registra bajo el prefijo /empresas
empresas_bp = Blueprint("empresas", __name__, url_prefix="/empresas")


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

    # Delegación de la creación al service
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

    # Actualiza dinámicamente solo los atributos existentes en el modelo
    for key, value in data.items():
        if hasattr(empresa, key):
            setattr(empresa, key, value)

    # Confirma los cambios en la base de datos
    from extensions import db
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
    from extensions import db
    db.session.delete(empresa)
    db.session.commit()

    # Retorna confirmación de eliminación
    return jsonify({"message": "Empresa eliminada correctamente"}), 200
