from extensions import db


class Empresa(db.Model):
    """
    Modelo Empresa.

    Representa a una empresa o cliente del sistema.
    Cada empresa agrupa usuarios y se identifica de forma única
    a nivel interno (id) y a nivel operativo mediante un TAG numérico.
    """

    # Nombre de la tabla en la base de datos
    __tablename__ = "empresas"

    # ======================
    # IDENTIDAD
    # ======================

    # Identificador único interno de la empresa (PK)
    # Se utiliza para relaciones (FK) y operaciones internas del sistema
    id = db.Column(db.Integer, primary_key=True)

    # ✅ TAG de la empresa (SOLO NÚMEROS)
    # Identificador operativo usado por la plataforma.
    # Se guarda como string para:
    # - Evitar pérdida de ceros a la izquierda (ej: "00123")
    # - Evitar problemas de tamaño/overflow si crece
    # - Mantener consistencia con validación en frontend/back
    tag = db.Column(
        db.String(20),
        unique=True,     # No puede repetirse entre empresas
        nullable=False,  # Obligatorio
        index=True       # Mejora búsquedas por tag (filters / lookups)
    )

    # ======================
    # DATOS LEGALES
    # ======================

    # Razón social de la empresa
    razon_social = db.Column(db.String(150), nullable=False)

    # RUT de la empresa (único)
    rut = db.Column(db.String(20), unique=True, nullable=False)

    # Dirección de la casa matriz
    casa_matriz = db.Column(db.String(200))

    # Correo electrónico de contacto de la empresa
    email = db.Column(db.String(120))

    # ======================
    # METADATOS
    # ======================

    # Fecha y hora de creación del registro
    # Se asigna automáticamente al momento de insertar el registro
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        nullable=False
    )

    # Indica si la empresa se encuentra activa en el sistema
    # Permite desactivar empresas sin eliminar registros
    is_active = db.Column(db.Boolean, default=True)

    # ======================
    # RELACIONES
    # ======================

    # Relación uno a muchos con usuarios
    # Una empresa puede tener múltiples usuarios asociados
    users = db.relationship(
        "User",
        backref="empresa",  # Permite acceder a la empresa desde el usuario
        lazy=True           # Carga los usuarios solo cuando se accede a la relación
    )

    # ======================
    # MÉTODOS
    # ======================
    def to_dict(self):
        """
        Convierte la instancia del modelo Empresa a un diccionario.

        Se utiliza para serializar el objeto y enviarlo como respuesta JSON
        en la API, evitando exponer atributos internos innecesarios.
        """
        return {
            # ID interno (PK)
            "id": self.id,

            # ✅ TAG operativo (SOLO NÚMEROS)
            "tag": self.tag,

            # Datos legales / contacto
            "razon_social": self.razon_social,
            "rut": self.rut,
            "casa_matriz": self.casa_matriz,
            "email": self.email,

            # Estado
            "is_active": self.is_active,
        }
