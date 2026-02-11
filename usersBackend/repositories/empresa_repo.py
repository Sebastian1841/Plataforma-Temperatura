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
        Obtiene una empresa a partir de su ID.

        Parámetros:
            empresa_id (int): identificador de la empresa

        Retorna:
            Empresa | None: empresa encontrada o None si no existe
        """
        return Empresa.query.get(empresa_id)

    @staticmethod
    def get_by_app_id(app_id):
        """
        Obtiene una empresa a partir de su app_id externo.

        Este identificador se utiliza para vincular
        información proveniente de sistemas externos
        como GPS Gate.

        Parámetros:
            app_id (str): identificador externo de la empresa

        Retorna:
            Empresa | None: empresa encontrada o None si no existe
        """
        return Empresa.query.filter_by(app_id=app_id).first()

    @staticmethod
    def create(data):
        """
        Crea y persiste una nueva empresa en la base de datos.

        Parámetros:
            data (dict): diccionario con los datos de la empresa

        Retorna:
            Empresa: instancia de la empresa creada
        """
        # Crea la instancia del modelo Empresa usando los datos recibidos
        empresa = Empresa(**data)

        # Agrega la empresa a la sesión de base de datos
        db.session.add(empresa)

        # Confirma la transacción
        db.session.commit()

        # Retorna la empresa creada
        return empresa
