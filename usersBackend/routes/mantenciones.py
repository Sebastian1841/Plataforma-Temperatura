from flask import Blueprint, jsonify, request

# =========================
# 🛠 BLUEPRINT MANTENCIONES
# =========================

# Blueprint del módulo de mantenciones
# Actualmente funciona como simulación temporal (mock)
mantenciones_bp = Blueprint("mantenciones", __name__)


# =========================
# 🧪 BASE DE DATOS TEMPORAL
# =========================

# Estructura en memoria para simular persistencia
# Formato esperado:
# {
#   empresa_id: {
#       patente: [ { datos_mantencion }, ... ]
#   }
# }
#
# ⚠️ Esta estructura NO es persistente y se perderá
# al reiniciar la aplicación.
db = {}


# =========================
# 📋 LISTAR MANTENCIONES
# =========================
@mantenciones_bp.route(
    "/empresas/<empresa_id>/mantenciones",
    methods=["GET"]
)
def get_mantenciones(empresa_id):
    """
    Obtiene todas las mantenciones asociadas a una empresa.

    Implementación temporal:
    - No consulta base de datos real
    - Retorna información desde un diccionario en memoria
    """

    # Retorna las mantenciones de la empresa solicitada
    # Si no existen, retorna un diccionario vacío
    return jsonify(db.get(empresa_id, {}))


# =========================
# ➕ CREAR MANTENCIÓN
# =========================
@mantenciones_bp.route(
    "/empresas/<empresa_id>/mantenciones",
    methods=["POST"]
)
def create_mantencion(empresa_id):
    """
    Crea una nueva mantención para una empresa y patente específica.

    Implementación temporal:
    - Almacena los datos en memoria
    - No realiza validaciones de negocio
    """

    # Obtiene el body JSON enviado en la request
    data = request.json

    # Obtiene la patente asociada a la mantención
    patente = data.get("patente")

    # Inicializa la estructura para la empresa si no existe
    db.setdefault(empresa_id, {})

    # Inicializa la lista de mantenciones para la patente si no existe
    db[empresa_id].setdefault(patente, [])

    # Agrega la mantención a la lista correspondiente
    db[empresa_id][patente].append(data)

    # Retorna confirmación de creación
    return jsonify({"ok": True, "data": data}), 201
