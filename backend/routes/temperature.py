"""
routes/temperature.py

Blueprint: temperature

Este módulo expone endpoints de apoyo para el "módulo de temperaturas":
- Obtener patentes desde GPS Gate
- Detectar variables/keys de temperatura disponibles (para dropdown)
- Consultar histórico por rango
- Consultar último track (tiempo real)

Integración
- Usa services.gpsgate.GpsGateService como cliente/adapter hacia GPS Gate.
- Todos los endpoints retornan JSON con cabeceras no-cache para evitar 304/ETag
  (importante en UI dinámica con filtros y dropdowns).

Variables de entorno
- GPSGATE_APP_ID: int (default: 176)
- GPSGATE_GROUP_ID: int (default: 6870)
- GPSGATE_TOKEN_ENV: str, nombre de la variable donde está el token (default: GPSGATE_TOKEN)
- TEMP_API_DEBUG: "1" para logs del blueprint (default: "0")

Notas
- Este archivo está escrito para ser "frontend-friendly":
  * tolera múltiples formatos de arrays en querystring (user_ids / user_ids[])
  * cuando NO hay selección de filtros, devuelve [] para no poblar dropdown antes de tiempo
"""

import os
import re
from flask import Blueprint, request, jsonify, make_response
from services.gpsgate import GpsGateService

bp = Blueprint("temperature", __name__)

# =========================
# CONFIG (por env, con defaults)
# =========================
# Identificadores de GPS Gate (por cliente/instalación)
GPSGATE_APP_ID = int(os.getenv("GPSGATE_APP_ID", "176"))
GPSGATE_GROUP_ID = int(os.getenv("GPSGATE_GROUP_ID", "6870"))

# Nombre de la env var que contiene el token real (evita hardcodear secretos)
GPSGATE_TOKEN_ENV = os.getenv("GPSGATE_TOKEN_ENV", "GPSGATE_TOKEN")

# Debug controlado por env
# TEMP_API_DEBUG=1 imprime logs del blueprint en stdout
TEMP_API_DEBUG = os.getenv("TEMP_API_DEBUG", "0") == "1"


def _dbg(*args):
    """
    Logger mínimo para debugging local.
    Se activa con TEMP_API_DEBUG=1.
    """
    if TEMP_API_DEBUG:
        print("[TEMP_API]", *args, flush=True)


# Cliente/adapter hacia GPS Gate
gps = GpsGateService(
    application_id=GPSGATE_APP_ID,
    group_id=GPSGATE_GROUP_ID,
    token_env=GPSGATE_TOKEN_ENV,
)


# =========================
# HELPERS
# =========================
def _no_cache(resp):
    """
    Desactiva caché del navegador/proxy y evita respuestas 304/ETag.

    ¿Por qué?
    - Estos endpoints alimentan UI dinámica (dropdowns/tablas).
    - Si el browser cachea y responde 304, el frontend puede quedarse con datos antiguos
      al cambiar filtros rápido (user_id/rango).

    Nota:
    - Se elimina ETag si existe, para forzar respuesta fresca.
    """
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    resp.headers.pop("ETag", None)
    return resp


def _ok(payload, status=200):
    """
    Respuesta JSON estándar con no-cache.

    Args:
        payload (any): Objeto JSON serializable.
        status (int): HTTP status code.

    Returns:
        Response: Flask response JSON con cabeceras no-cache.
    """
    resp = make_response(jsonify(payload), status)
    return _no_cache(resp)


def _err(message, status=400, extra=None):
    """
    Respuesta de error homogénea.

    Args:
        message (str): Mensaje de error amigable para UI.
        status (int): Código HTTP.
        extra (dict|None): Detalle adicional (ej: {"detail": "..."}).

    Returns:
        Response: {"error": message, ...} con no-cache.
    """
    body = {"error": message}
    if extra:
        body.update(extra)
    return _ok(body, status=status)


def _sort_temp_keys(keys):
    """
    Ordena keys de temperatura de forma "humana":
      temperatura_1, temperatura_2, ..., temperatura_10

    Reglas:
    - Si el string termina con número: usa ese número como prioridad.
    - Si no termina con número, pero contiene un número: intenta usarlo igual.
    - Si no hay números: lo manda al final.
    - Elimina duplicados preservando orden inicial antes de ordenar.

    Args:
        keys (list[str]|None): Lista de keys.

    Returns:
        list[str]: Lista única y ordenada.

    Importante:
        OJO: acá NO se fuerza temperatura_1 como default,
        porque en algunos casos queremos poder devolver [] (sin selección).
        El fallback (temperatura_1) se aplica en endpoints puntuales cuando corresponde.
    """

    def key_fn(k):
        if not isinstance(k, str):
            return (999999, str(k))
        m = re.search(r"(\d+)$", k)  # número al final
        if m:
            return (int(m.group(1)), k)
        m2 = re.search(r"(\d+)", k)  # primer número encontrado
        if m2:
            return (int(m2.group(1)), k)
        return (999999, k)

    unique = []
    seen = set()
    for k in keys or []:
        if isinstance(k, str) and k not in seen:
            seen.add(k)
            unique.append(k)

    unique.sort(key=key_fn)
    return unique


# =========================
# PATENTES
# =========================
@bp.route("/patentes", methods=["GET", "OPTIONS"])
def patentes():
    """
    Obtiene la lista de patentes desde GPS Gate.

    Returns:
        200: JSON con patentes (formato entregado por gps.get_patentes()).
        500: {"error": "...", "detail": "..."} si falla la integración.
    """
    _dbg("-> /patentes", "args=", dict(request.args))
    try:
        data = gps.get_patentes()
        _dbg("<- /patentes", "count=", len(data))
        return _ok(data)
    except Exception as e:
        _dbg("!! /patentes error:", repr(e))
        return _err("Error obteniendo patentes", 500, {"detail": str(e)})


# =========================
# VARIABLES DE TEMPERATURA (para dropdown)
# =========================
@bp.route("/temperaturas/variables", methods=["GET", "OPTIONS"])
def temperaturas_variables():
    """
    Detecta variables/keys de temperatura disponibles para el dropdown del frontend.

    Devuelve keys normalizadas, por ejemplo:
      ["temperatura_1", "temperatura_2", ...]

    Soporta 3 modos:

    1) Multi-user por rango:
       /temperaturas/variables?user_ids=965&user_ids=966&from_date=...&to_date=...
       (también acepta user_ids[]=965&user_ids[]=966)

       Comportamiento:
       - Consulta keys por cada user_id en el rango
       - Une (merge) todas las keys en un set (sin duplicados)
       - Ordena con _sort_temp_keys()

    2) Single-user por rango:
       /temperaturas/variables?user_id=965&from_date=...&to_date=...

    3) Sin selección (sin user_id(s) / sin rango):
       Retorna [] para que el dropdown NO muestre opciones por defecto antes de seleccionar.

    Query params:
        user_ids / user_ids[] (repetible): IDs de usuario GPS Gate (string, se castean a int)
        user_id (string)
        from_date (string)
        to_date (string)
        debug=1 (opcional): retorna payload enriquecido con modo + parámetros recibidos

    Returns:
        200:
          - lista de strings (modo normal)
          - dict con debug (si debug=1)
        500: {"error": "..."} si ocurre un error interno
    """
    args = dict(request.args)
    _dbg("-> /temperaturas/variables", "args=", args)

    try:
        # Aceptar user_ids y user_ids[] (axios a veces manda con brackets)
        user_ids = (
            request.args.getlist("user_ids")
            or request.args.getlist("user_ids[]")
            or []
        )

        user_id = request.args.get("user_id")
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        mode = "none"
        keys = []

        # 1) Multi-user por rango
        if user_ids and from_date and to_date:
            mode = "range_multi"
            merged = set()

            for uid in user_ids:
                try:
                    uid_int = int(uid)
                except Exception:
                    _dbg("invalid user_id in user_ids:", uid)
                    continue

                try:
                    k = gps.get_temperature_keys_for_range(
                        uid_int, from_date, to_date
                    ) or []
                    for kk in k:
                        if isinstance(kk, str):
                            merged.add(kk)
                except Exception as e:
                    # No cortamos todo el endpoint por un user_id malo:
                    # se loggea y se sigue con los demás.
                    _dbg("range keys error user_id=", uid, "err=", repr(e))

            keys = _sort_temp_keys(list(merged))

        # 2) Single-user por rango
        elif user_id and from_date and to_date:
            mode = "range_single"
            keys = gps.get_temperature_keys_for_range(
                int(user_id), from_date, to_date
            ) or []
            keys = _sort_temp_keys(keys)

        # 3) Sin selección => no fallback
        else:
            mode = "none"
            keys = []  # clave: no mostrar nada antes de seleccionar

        # Fallback opcional:
        # Si hay rango pero GPS Gate no retornó variables, evitamos dropdown vacío.
        # (Esto es útil si la UI requiere al menos una variable para consultar/plotear).
        if mode in ("range_multi", "range_single") and not keys:
            keys = ["temperatura_1"]

        debug = request.args.get("debug") == "1"
        payload = (
            keys
            if not debug
            else {
                "keys": keys,
                "mode": mode,
                "received": {
                    "user_id": user_id,
                    "user_ids": user_ids,
                    "from_date": from_date,
                    "to_date": to_date,
                },
                "app_id": GPSGATE_APP_ID,
                "group_id": GPSGATE_GROUP_ID,
            }
        )

        _dbg("<- /temperaturas/variables", "mode=", mode, "keys=", keys)
        return _ok(payload)

    except Exception as e:
        _dbg("!! /temperaturas/variables error:", repr(e))
        return _err("Error detectando variables de temperatura", 500, {"detail": str(e)})


# =========================
# HISTÓRICO POR RANGO
# =========================
@bp.route("/temperaturas", methods=["GET", "OPTIONS"])
def temperaturas():
    """
    Retorna el histórico de temperaturas en un rango.

    Query params requeridos:
      - user_id (int en string)
      - from_date (string)
      - to_date (string)

    Query params opcionales:
      - order=asc|desc : orden del histórico (default: asc)
      - include_keys=1 : además de rows, retorna variables detectadas en la respuesta:
            { "variables": [...], "rows": [...] }

    Returns:
      200:
        - rows (lista) si include_keys=0
        - {variables, rows} si include_keys=1
      400: si faltan parámetros
      500: error interno / integración
    """
    args = dict(request.args)
    _dbg("-> /temperaturas", "args=", args)

    user_id = request.args.get("user_id")
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    order = request.args.get("order", "asc")
    include_keys = request.args.get("include_keys", "0")

    if not user_id or not from_date or not to_date:
        return _err("Parámetros requeridos: user_id, from_date, to_date", 400)

    try:
        rows = gps.get_temperaturas_rango(
            int(user_id), from_date, to_date, order=order
        )

        if include_keys == "1":
            keys = gps.get_temperature_keys_from_rows(rows)
            keys = _sort_temp_keys(keys) or ["temperatura_1"]
            _dbg("<- /temperaturas include_keys=1", "rows=", len(rows), "keys=", keys)
            return _ok({"variables": keys, "rows": rows})

        _dbg("<- /temperaturas", "rows=", len(rows))
        return _ok(rows)

    except Exception as e:
        _dbg("!! /temperaturas error:", repr(e))
        return _err("Error obteniendo temperaturas", 500, {"detail": str(e)})


# =========================
# TIEMPO REAL (ÚLTIMO TRACK)
# =========================
@bp.route("/temperaturas/actual", methods=["GET", "OPTIONS"])
def temperaturas_actual():
    """
    Retorna temperaturas actuales (último track / último dato disponible).

    Query params opcionales:
      - include_keys=1 : retorna {variables, rows} detectadas desde rows

    Returns:
      200: rows o {variables, rows}
      500: error interno / integración
    """
    args = dict(request.args)
    _dbg("-> /temperaturas/actual", "args=", args)

    include_keys = request.args.get("include_keys", "0")

    try:
        rows = gps.get_temperaturas_actuales()

        if include_keys == "1":
            keys = gps.get_temperature_keys_from_rows(rows)
            keys = _sort_temp_keys(keys) or ["temperatura_1"]
            _dbg("<- /temperaturas/actual include_keys=1", "rows=", len(rows), "keys=", keys)
            return _ok({"variables": keys, "rows": rows})

        _dbg("<- /temperaturas/actual", "rows=", len(rows))
        return _ok(rows)

    except Exception as e:
        _dbg("!! /temperaturas/actual error:", repr(e))
        return _err("Error obteniendo temperaturas actuales", 500, {"detail": str(e)})
