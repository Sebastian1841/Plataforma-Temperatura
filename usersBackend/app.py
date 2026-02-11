"""
app.py

Punto de entrada principal de la aplicación Flask.
Aquí se configura la aplicación, se inicializan extensiones,
se registran rutas y se ejecutan tareas de arranque.
"""

from flask import Flask, request
from flask_cors import CORS
import logging

from config import Config
from extensions import db

# ======================
# ROUTES
# ======================

# Blueprints principales de la aplicación
from routes import auth_bp, users_bp, empresas_bp

# Blueprint de mantenciones (implementación temporal / mock)
from routes.mantenciones import mantenciones_bp  # 👈 NUEVO

# ======================
# MODELOS
# ======================

# Importación explícita de modelos para que SQLAlchemy
# los registre correctamente antes de crear las tablas
from models import User, Role
from models.empresa import Empresa

# ======================
# SEED
# ======================

# Servicio encargado de inicializar roles y usuario admin
from services.seed_service import seed_roles_and_admin


def create_app():
    """
    Factory de la aplicación Flask.

    Permite crear instancias de la app de forma controlada,
    facilitando testing, configuración por entorno y escalabilidad.
    """

    # Inicializa la aplicación Flask
    app = Flask(__name__)

    # Carga la configuración desde la clase Config
    app.config.from_object(Config)

    # ======================
    # LOGGING
    # ======================

    # Configuración básica del sistema de logs
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
    )

    # ======================
    # EXTENSIONES
    # ======================

    # Habilita CORS para permitir llamadas desde el frontend
    CORS(app)

    # Inicializa SQLAlchemy con la aplicación
    db.init_app(app)

    # ======================
    # BLUEPRINTS
    # ======================

    # Registro de rutas de autenticación
    app.register_blueprint(auth_bp, url_prefix="/auth")

    # Registro de rutas de usuarios
    app.register_blueprint(users_bp, url_prefix="/users")

    # Registro de rutas de empresas
    app.register_blueprint(empresas_bp, url_prefix="/empresas")

    # 🔧 NUEVO: rutas de mantenciones (simulación temporal)
    app.register_blueprint(mantenciones_bp, url_prefix="/empresas")

    # ======================
    # LOG REQUEST / RESPONSE
    # ======================

    @app.before_request
    def log_request():
        """
        Loggea cada request entrante.
        Útil para auditoría y debugging.
        """
        app.logger.info("REQ %s %s", request.method, request.path)

    @app.after_request
    def log_response(response):
        """
        Loggea cada respuesta saliente con su status code.
        """
        app.logger.info(
            "RES %s %s -> %s", request.method, request.path, response.status_code
        )
        return response

    # ======================
    # ERROR HANDLER GLOBAL
    # ======================

    @app.errorhandler(Exception)
    def handle_exception(e):
        """
        Manejador global de errores no controlados.

        Evita exponer trazas internas al cliente
        y registra el error en los logs.
        """
        app.logger.exception("Unhandled exception")
        return {"error": "Internal server error"}, 500

    # ======================
    # DB INIT + SEED
    # ======================

    # Contexto de aplicación necesario para operaciones con la DB
    with app.app_context():
        # Crea las tablas si no existen
        db.create_all()

        # Ejecuta el seed de roles y usuario administrador
        seed_roles_and_admin()

    # Retorna la aplicación configurada
    return app


# ======================
# ENTRYPOINT
# ======================
if __name__ == "__main__":
    # Crea la app usando la factory
    app = create_app()

    # Ejecuta el servidor Flask
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
