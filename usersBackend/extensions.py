"""
extensions.py

Archivo central para inicializar extensiones compartidas
por toda la aplicación.

Este patrón permite:
- Evitar imports circulares
- Usar Application Factory correctamente
- Compartir instancias únicas (singleton-like)
"""

from flask_sqlalchemy import SQLAlchemy


# ==========================
# 🗄 BASE DE DATOS (SQLAlchemy)
# ==========================

# Instancia global de SQLAlchemy.
#
# ⚠️ Importante:
# - NO se inicializa aquí con la app
# - Se inicializa en create_app() usando db.init_app(app)
#
# Beneficios de este enfoque:
# - Permite usar Application Factory
# - Evita dependencias circulares entre módulos
# - Permite importar `db` desde cualquier parte del proyecto
#   (models, repositories, services)
# - Mantiene la configuración desacoplada de la inicialización
db = SQLAlchemy()
