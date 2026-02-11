import os
import re
from flask import Blueprint, request, jsonify, make_response
from services.gpsgate import GpsGateService

bp = Blueprint("temperature", __name__)

# =========================
# CONFIG (por env, con defaults)
# =========================
GPSGATE_APP_ID = int(os.getenv("GPSGATE_APP_ID", "176"))
GPSGATE_GROUP_ID = int(os.getenv("GPSGATE_GROUP_ID", "6870"))
GPSGATE_TOKEN_ENV = os.getenv("GPSGATE_TOKEN_ENV", "GPSGATE_TOKEN")

# ✅ debug controlado por env
# TEMP_API_DEBUG=1 imprime logs del blueprint
TEMP_API_DEBUG = os.getenv("TEMP_API_DEBUG", "0") == "1"


def _dbg(*args):
    if TEMP_API_DEBUG:
        print("[TEMP_API]", *args, flush=True)


gps = GpsGateService(
    application_id=GPSGATE_APP_ID,
    group_id=GPSGATE_GROUP_ID,
    token_env=GPSGATE_TOKEN_ENV,
)


# =========================
# HELPERS
# =========================
def _no_cache(resp):
    """Evita 304/ETag para endpoints que alimentan UI dinámica (dropdown/tabla)."""
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    resp.headers.pop("ETag", None)
    return resp


def _ok(payload, status=200):
    resp = make_response(jsonify(payload), status)
    return _no_cache(resp)


def _err(message, status=400, extra=None):
    body = {"error": message}
    if extra:
        body.update(extra)
    return _ok(body, status=status)


def _sort_temp_keys(keys):
    """
    Ordena: temperatura_1, temperatura_2, ...
    Si algo no calza, lo deja al final.
    """

    def key_fn(k):
        if not isinstance(k, str):
            return (999999, str(k))
        m = re.search(r"(\d+)$", k)
        if m:
            return (int(m.group(1)), k)
        m2 = re.search(r"(\d+)", k)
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

    # 👇 OJO: ahora NO forzamos temperatura_1 como default acá,
    # porque queremos poder devolver [] cuando no hay selección.
    return unique


# =========================
# PATENTES
# =========================
@bp.route("/patentes", methods=["GET", "OPTIONS"])
def patentes():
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
    Devuelve keys NORMALIZADAS: ["temperatura_1","temperatura_2",...]
    Soporta 3 modos:

    1) Multi-user por rango:
       /temperaturas/variables?user_ids=965&user_ids=966&from_date=...&to_date=...
       (también acepta user_ids[]=965&user_ids[]=966)

    2) Single-user por rango:
       /temperaturas/variables?user_id=965&from_date=...&to_date=...

    3) Sin selección (sin user_id(s)/rango):
       devuelve []  ✅ (para que NO aparezca nada antes de seleccionar)
    """
    args = dict(request.args)
    _dbg("-> /temperaturas/variables", "args=", args)

    try:
        # ✅ aceptar user_ids y user_ids[] (axios a veces manda con brackets)
        user_ids = request.args.getlist("user_ids") or request.args.getlist("user_ids[]") or []

        user_id = request.args.get("user_id")
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        mode = "none"
        keys = []

        # 1) multi-user por rango (lo que necesitas)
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
                    k = gps.get_temperature_keys_for_range(uid_int, from_date, to_date) or []
                    for kk in k:
                        if isinstance(kk, str):
                            merged.add(kk)
                except Exception as e:
                    _dbg("range keys error user_id=", uid, "err=", repr(e))

            keys = _sort_temp_keys(list(merged))

        # 2) single-user por rango
        elif user_id and from_date and to_date:
            mode = "range_single"
            keys = gps.get_temperature_keys_for_range(int(user_id), from_date, to_date) or []
            keys = _sort_temp_keys(keys)

        # 3) SIN SELECCIÓN => NO FALLBACK
        else:
            mode = "none"
            keys = []  # ✅ importantísimo: no mostrar nada antes de seleccionar

        # Si quieres asegurar que SIEMPRE haya al menos una opción cuando hay rango:
        # (esto evita dropdown vacío si el rango no tiene variables)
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
        rows = gps.get_temperaturas_rango(int(user_id), from_date, to_date, order=order)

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
