import os
import time
import traceback
import logging
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
from flask_cors import CORS

# 🔴 IMPORTANTE: Matplotlib en modo servidor
import matplotlib
matplotlib.use("Agg")

from routes.temperature import bp as temperature_bp
from routes.reports import bp as reports_bp

load_dotenv()

app = Flask(__name__)

# =========================
# ✅ FAVICON (evita 500 /favicon.ico)
# =========================
@app.get("/favicon.ico")
def favicon():
    static_dir = os.path.join(app.root_path, "static")
    icon_path = os.path.join(static_dir, "favicon.ico")

    # Si existe, lo sirve
    if os.path.exists(icon_path):
        return send_from_directory(
            static_dir,
            "favicon.ico",
            mimetype="image/vnd.microsoft.icon"
        )

    # Si no existe, NO revienta (el navegador igual lo pide)
    return ("", 204)


# =========================
# LOGGING (DEV)
# =========================
app.logger.setLevel(logging.DEBUG)

# =========================
# CORS (Vue → Flask)
# =========================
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
    request._t0 = time.time()
    app.logger.debug(f"--> {request.method} {request.path}  args={dict(request.args)}")

@app.after_request
def _log_response(resp):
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
app.register_blueprint(temperature_bp, url_prefix="/api")
app.register_blueprint(reports_bp, url_prefix="/api")

# =========================
# HEALTH CHECK
# =========================
@app.route("/health")
def health():
    return {"status": "ok"}

# =========================
# MAIN
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
