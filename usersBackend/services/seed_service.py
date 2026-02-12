"""
seed/seed_roles_and_admin.py

Inicialización de roles y usuario administrador del sistema.

Este script se ejecuta normalmente una sola vez (o en cada arranque controlado)
para asegurar que:
- existan los roles base del sistema
- exista una empresa interna del sistema
- exista un usuario administrador funcional
"""

from models import Role, User
from models.empresa import Empresa
from extensions import db
from werkzeug.security import generate_password_hash


def seed_roles_and_admin():
    """
    Inicializa roles base y el usuario administrador.

    Este método es idempotente:
    - Si los registros existen, los actualiza
    - Si no existen, los crea
    """

    # ======================
    # PERMISOS BASE
    # ======================

    # Permisos comunes del sistema
    base_permissions = [
        "dashboard.ver",
        # 🌡️ Temperaturas
        "temperaturas.ver",
        "temperaturas.exportar",
    ]

    # ======================
    # ADMIN → TODOS LOS PERMISOS
    # ======================

    admin_permissions = base_permissions + [
        # Usuarios
        "usuarios.ver",
        "usuarios.crear",
        "usuarios.editar",
        "usuarios.eliminar",
        # Empresas
        "empresas.ver",
        "empresas.crear",
        "empresas.editar",
        "empresas.eliminar",
    ]

    # ======================
    # USUARIO ESTÁNDAR
    # ======================

    user_permissions = base_permissions

    # ======================
    # UPSERT ROLES
    # ======================

    def upsert_role(key, name, permissions):
        """
        Crea o actualiza un rol según su clave interna.

        - Si el rol existe, se actualizan SIEMPRE los permisos
        - Garantiza sincronización al modificar permisos en el tiempo
        """

        role = Role.query.filter_by(key=key).first()

        if not role:
            role = Role(
                key=key,
                name=name,
                permissions=permissions,
            )
            db.session.add(role)
        else:
            role.permissions = permissions

        return role

    # Rol administrador
    admin_role = upsert_role(
        key="admin",
        name="Administrador",
        permissions=admin_permissions,
    )

    # Rol usuario estándar
    user_role = upsert_role(
        key="user",
        name="Usuario",
        permissions=user_permissions,
    )

    # ======================
    # EMPRESA SISTEMA
    # ======================

    # ✅ NUEVO: Empresa interna ahora se identifica por TAG (solo números)
    # Puedes cambiar el tag del sistema si quieres (ej: "999999")
    SYSTEM_TAG = "0"

    system_empresa = Empresa.query.filter_by(tag=SYSTEM_TAG).first()

    if not system_empresa:
        system_empresa = Empresa(
            # ✅ NUEVO: tag numérico (reemplaza app_id)
            tag=SYSTEM_TAG,
            razon_social="Sistema Interno",
            rut="00.000.000-0",
            casa_matriz="Sistema",
            email="sistema@interno.local",
            is_active=True,
        )
        db.session.add(system_empresa)
    else:
        # ✅ Idempotencia: si ya existe, aseguramos que mantenga datos base
        system_empresa.razon_social = system_empresa.razon_social or "Sistema Interno"
        system_empresa.rut = system_empresa.rut or "00.000.000-0"
        system_empresa.casa_matriz = system_empresa.casa_matriz or "Sistema"
        system_empresa.email = system_empresa.email or "sistema@interno.local"
        system_empresa.is_active = True

    # Asegura IDs disponibles
    db.session.flush()

    # ======================
    # USUARIO ADMIN (UPSERT)
    # ======================

    admin_user = User.query.filter_by(username="admin").first()

    if not admin_user:
        admin_user = User(
            username="admin",
            password_hash=generate_password_hash("admin123"),
            nombre="Administrador",
            apellido="Sistema",
            email="admin@sistema.local",
            telefono="",
            ciudad="",
            comuna="",
            empresa_id=system_empresa.id,
            role_id=admin_role.id,
        )
        db.session.add(admin_user)
    else:
        # Garantiza que el admin SIEMPRE sea admin
        admin_user.role_id = admin_role.id
        admin_user.empresa_id = system_empresa.id

    db.session.commit()
