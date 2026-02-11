"""
config.py

Configuración central de la aplicación Flask.

Este archivo define la clase Config, utilizada por la Application Factory
para cargar parámetros desde variables de entorno.

Permite:
- Separar configuración del código
- Soportar distintos entornos (dev / prod)
- Evitar hardcodear credenciales sensibles
"""

import os


class Config:
    """
    Clase de configuración base para Flask.

    Los valores se obtienen desde variables de entorno,
    con valores por defecto pensados para desarrollo.
    """

    # ==========================
    # 🔐 SEGURIDAD
    # ==========================

    # Clave secreta usada por Flask para:
    # - sesiones
    # - cookies firmadas
    # - tokens internos
    #
    # ⚠️ En producción este valor DEBE venir desde
    # una variable de entorno segura
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")

    # ==========================
    # 🐞 MODO DEBUG
    # ==========================

    # Controla:
    # - logs detallados
    # - mensajes de error extendidos
    # - recarga de código (si está habilitada)
    #
    # Se compara como string porque las variables de entorno
    # siempre llegan como texto
    DEBUG = os.getenv("FLASK_DEBUG", "true") == "true"

    # ==========================
    # 🗄 BASE DE DATOS
    # ==========================

    # URI de conexión para SQLAlchemy
    # Ejemplo:
    # postgresql://user:password@host:port/dbname
    #
    # ⚠️ Debe definirse siempre en el entorno
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    # ==========================
    # ⚙️ SQLALCHEMY
    # ==========================

    # Desactiva el sistema de tracking de cambios de SQLAlchemy
    # Reduce el consumo de memoria y mejora el rendimiento
    SQLALCHEMY_TRACK_MODIFICATIONS = False
