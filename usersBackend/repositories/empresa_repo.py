from models.empresa import Empresa
from extensions import db


class EmpresaRepository:
    """
    Repositorio de Empresa.

    Encapsula todas las operaciones de acceso a datos
    relacionadas con el modelo Empresa, evitando que
    otras capas del sistema interactúen directamente
    con la base de datos.
    """

    @staticmethod
    def get_all():
        """
        Obtiene todas las empresas registradas en el sistema.

        Retorna:
            list[Empresa]: lista de instancias Empresa
        """
        return Empresa.query.all()

    @staticmethod
    def get_by_id(empresa_id):
        """
        Obtiene una empresa a partir de su ID interno.

        Parámetros:
            empresa_id (int): identificador interno de la empresa

        Retorna:
            Empresa | None: empresa encontrada o None si no existe
        """
        return Empresa.query.get(empresa_id)

    @staticmethod
    def get_by_tag(tag):
        """
        Obtiene una empresa a partir de su TAG (solo números).

        Este identificador se utiliza como referencia operativa
        en la plataforma, y es único por empresa.

        Parámetros:
            tag (str | int): tag de la empresa (se normaliza a string)

        Retorna:
            Empresa | None: empresa encontrada o None si no existe
        """
        # Normaliza a string y elimina cualquier carácter no numérico
        # (defensivo: aunque el frontend ya lo valida, así evitamos basura)
        tag = str(tag).strip()
        tag = "".join([c for c in tag if c.isdigit()])

        # Si después de sanitizar queda vacío, no buscamos nada
        if not tag:
            return None

        # Retorna la empresa por tag
        return Empresa.query.filter_by(tag=tag).first()

    @staticmethod
    def create(data):
        """
        Crea y persiste una nueva empresa en la base de datos.

        Parámetros:
            data (dict): diccionario con los datos de la empresa

        Retorna:
            Empresa: instancia de la empresa creada
        """
        # ✅ Sanitiza el tag si viene (debería venir siempre por ser required)
        if "tag" in data and data["tag"] is not None:
            data["tag"] = "".join([c for c in str(data["tag"]).strip() if c.isdigit()])

        # Crea la instancia del modelo Empresa usando los datos recibidos
        empresa = Empresa(**data)

        # Agrega la empresa a la sesión de base de datos
        db.session.add(empresa)

        # Confirma la transacción
        db.session.commit()

        # Retorna la empresa creada
        return empresa
