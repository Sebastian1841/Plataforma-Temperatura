"""
app.py

Entry-point del backend Flask.

Responsabilidades:
- Cargar variables de entorno (.env)
- Configurar Flask + CORS (frontend Vue -> backend)
- Configurar Matplotlib para entorno servidor (sin GUI)
- Registrar blueprints (/api)
- Logging de requests/responses (modo DEV)
- Handler global de excepciones (DEV) para ver traceback en JSON
- Healthcheck simple (/health)

Notas:
- Este archivo está pensado para desarrollo/diagnóstico.
  En producción se recomienda:
    * desactivar debug=True
    * limitar traceback en responses (no exponer detalles)
    * configurar logging a archivo/STDOUT con formato estándar
"""

import os
import time
import traceback
import logging
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
from flask_cors import CORS

# Importante: Matplotlib en modo servidor (sin display).
# Evita errores cuando se generan gráficos en entornos headless (Docker, Linux server).
import matplotlib
matplotlib.use("Agg")

from routes.temperature import bp as temperature_bp
from routes.reports import bp as reports_bp

# Carga variables desde .env al entorno del proceso
load_dotenv()

app = Flask(__name__)

# =========================
# ✅ FAVICON
# =========================
@app.get("/favicon.ico")
def favicon():
    """
    Evita errores 404/500 por solicitudes automáticas del navegador a /favicon.ico.

    Comportamiento:
    - Si existe static/favicon.ico => lo sirve con mimetype correcto.
    - Si no existe => retorna 204 (No Content) para no generar ruido en logs.
    """
    static_dir = os.path.join(app.root_path, "static")
    icon_path = os.path.join(static_dir, "favicon.ico")

    if os.path.exists(icon_path):
        return send_from_directory(
            static_dir,
            "favicon.ico",
            mimetype="image/vnd.microsoft.icon"
        )

    return ("", 204)


# =========================
# LOGGING (DEV)
# =========================
# Nivel DEBUG para ver request/response en consola durante desarrollo.
# En producción conviene INFO/WARN y formateo estructurado.
app.logger.setLevel(logging.DEBUG)


# =========================
# CORS (Vue → Flask)
# =========================
# Permite que el frontend (ej: http://localhost:5173) consuma la API.
# Está restringido a rutas /api/*.
#
# Nota: origins="*" es cómodo en dev. En producción, recomienda limitar a tu dominio.
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
        }
    },
)


# =========================
# REQUEST LOGGER
# =========================
@app.before_request
def _start_timer():
    """
    Hook antes de cada request.
    - guarda timestamp inicial en request._t0
    - loggea método, path y query args
    """
    request._t0 = time.time()
    app.logger.debug(f"--> {request.method} {request.path}  args={dict(request.args)}")


@app.after_request
def _log_response(resp):
    """
    Hook después de cada request.
    - calcula duración en ms
    - loggea status code y tiempo
    """
    try:
        ms = int((time.time() - getattr(request, "_t0", time.time())) * 1000)
    except Exception:
        ms = -1
    app.logger.debug(f"<-- {request.method} {request.path}  {resp.status_code}  ({ms}ms)")
    return resp


# =========================
# ERROR HANDLER GLOBAL (DEV)
# =========================
@app.errorhandler(Exception)
def handle_exception(e):
    """
    Captura cualquier excepción no manejada y devuelve JSON con detalle.

    Esto es MUY útil en desarrollo (especialmente cuando el frontend llama endpoints),
    pero en producción NO se recomienda exponer traceback por seguridad.

    Response:
      500 JSON con:
      - error: str(e)
      - type: clase de excepción
      - path/method/args: contexto del request
      - traceback: stacktrace completo (dev only)
    """
    tb = traceback.format_exc()
    app.logger.error("🔥 UNHANDLED EXCEPTION")
    app.logger.error(tb)

    return (
        jsonify(
            {
                "error": str(e),
                "type": e.__class__.__name__,
                "path": request.path,
                "method": request.method,
                "args": request.args.to_dict(),
                "traceback": tb,
            }
        ),
        500,
    )


# =========================
# BLUEPRINTS
# =========================
# Los endpoints quedan bajo /api
# Ej:
# - /api/patentes
# - /api/temperaturas
# - /api/reports/temperatures/view
app.register_blueprint(temperature_bp, url_prefix="/api")
app.register_blueprint(reports_bp, url_prefix="/api")


# =========================
# HEALTH CHECK
# =========================
@app.route("/health")
def health():
    """
    Endpoint simple para verificar que el backend está vivo.
    Útil para:
    - Docker healthcheck
    - monitoreo simple
    """
    return {"status": "ok"}


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    """
    Modo desarrollo:
    - host 0.0.0.0 para poder acceder desde red/Docker
    - port desde env PORT (default 5000)
    - debug=True para autoreload + stack traces (DEV)
    """
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
