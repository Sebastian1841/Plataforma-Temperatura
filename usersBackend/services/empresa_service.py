"""
Servicio de dominio para Empresas.
"""

from flask import current_app
from repositories import EmpresaRepository
from extensions import db


class EmpresaService:
    """
    Capa de servicio para empresas.

    Aquí se define la lógica de negocio relacionada con:
    - visibilidad de empresas según rol
    - validaciones de acceso
    - creación controlada de empresas

    Esta capa NO maneja HTTP ni serialización.
    """

    # =========================
    # 🧼 HELPERS (SANITIZACIÓN)
    # =========================
    @staticmethod
    def _sanitize_numeric_tag(value):
        """
        Sanitiza un tag para que sea solo numérico.

        - Convierte a string
        - Elimina espacios
        - Elimina cualquier caracter que no sea dígito
        - Si queda vacío retorna "" (caller decide qué hacer)
        """
        if value is None:
            return ""
        s = str(value).strip()
        s = "".join([c for c in s if c.isdigit()])
        return s

    @staticmethod
    def listar_empresas(current_user):
        """
        Retorna las empresas visibles para el usuario autenticado.

        Regla de negocio:
        - Solo usuarios con rol admin pueden listar todas las empresas
        """
        # Obtiene la clave del rol del usuario autenticado
        role_key = current_user.role.key if current_user.role else None

        # El administrador puede ver todas las empresas
        if role_key == "admin":
            return EmpresaRepository.get_all()

        # Otros roles no tienen acceso al listado completo
        return []

    @staticmethod
    def obtener_empresa_por_id(empresa_id, current_user):
        """
        Obtiene una empresa específica validando visibilidad
        según el rol y la empresa asociada al usuario.
        """
        # Obtiene la clave del rol del usuario
        role_key = current_user.role.key if current_user.role else None

        # Busca la empresa por ID usando el repositorio
        empresa = EmpresaRepository.get_by_id(empresa_id)
        if not empresa:
            return None

        # El administrador puede acceder a cualquier empresa
        if role_key == "admin":
            return empresa

        # El usuario puede acceder solo a su propia empresa
        if current_user.empresa_id == empresa.id:
            return empresa

        # En cualquier otro caso, se niega el acceso
        return None

    @staticmethod
    def obtener_empresa_por_tag(tag, current_user):
        """
        Obtiene una empresa específica por TAG validando visibilidad
        según el rol y la empresa asociada al usuario.

        Útil si el frontend trabaja por tag (selección) pero el sistema
        igual necesita resolver la empresa real.
        """
        # Obtiene la clave del rol del usuario
        role_key = current_user.role.key if current_user.role else None

        # Sanitiza el tag (solo números)
        tag = EmpresaService._sanitize_numeric_tag(tag)
        if not tag:
            return None

        # Busca la empresa por TAG usando el repositorio
        empresa = EmpresaRepository.get_by_tag(tag)
        if not empresa:
            return None

        # El administrador puede acceder a cualquier empresa
        if role_key == "admin":
            return empresa

        # El usuario puede acceder solo a su propia empresa
        if current_user.empresa_id == empresa.id:
            return empresa

        # En cualquier otro caso, se niega el acceso
        return None

    @staticmethod
    def crear_empresa(data, current_user):
        """
        Crea una nueva empresa en el sistema.

        Regla de negocio:
        - Solo usuarios con rol admin pueden crear empresas
        """

        # Obtiene la clave del rol del usuario
        role_key = current_user.role.key if current_user.role else None

        # Bloquea el acceso si no es administrador
        if role_key != "admin":
            raise PermissionError("No autorizado para crear empresas")

        try:
            # =========================
            # ✅ VALIDACIONES DE TAG
            # =========================

            # Sanitiza el tag: solo números
            tag = EmpresaService._sanitize_numeric_tag(data.get("tag"))

            # Tag obligatorio
            if not tag:
                raise ValueError("Campo requerido faltante: tag (solo números)")

            # Tag único (si tu modelo lo define unique=True)
            # Evita duplicados a nivel de negocio (antes del error SQL)
            existente = EmpresaRepository.get_by_tag(tag)
            if existente:
                raise ValueError("Ya existe una empresa con este tag")

            # =========================
            # 📦 PAYLOAD PERSISTIBLE
            # =========================

            # Construye el payload que será persistido
            # Se mapean explícitamente los campos permitidos
            payload = {
                "razon_social": data["razon_social"],
                "rut": data["rut"],
                "email": data.get("email"),
                # 👇 Se mapea el nombre recibido desde el frontend
                "casa_matriz": data.get("direccion_casa_matriz"),
                # 👇 Nuevo identificador funcional para la empresa
                #     (solo números, 1 por empresa)
                "tag": tag,
                # Estado por defecto
                "is_active": True,
            }

            # Delegación de la creación al repositorio
            empresa = EmpresaRepository.create(payload)

            # Retorna la empresa creada
            return empresa

        except KeyError as e:
            # Error por falta de campos obligatorios en el payload
            current_app.logger.exception("Campo requerido faltante")
            raise ValueError(f"Campo requerido faltante: {str(e)}")

        except Exception:
            # Rollback de la sesión ante cualquier error inesperado
            db.session.rollback()
            current_app.logger.exception("Error creando empresa")
            raise
