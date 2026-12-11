"""
models/db_models.py – Modelos ORM (SQLAlchemy).

Responsabilidad: mapear las entidades de dominio a tablas de BD.
Estos modelos NO contienen lógica de negocio; esa vive en
los modelos de dominio (usuario.py, elemento.py).

Conversión:
  ORM → dominio : cls.to_domain()
  dominio → ORM : cls.from_domain()
"""
from app.database import db
from app.models.usuario  import Usuario  as UsuarioDominio
from app.models.elemento import (
    Elemento  as ElementoDominio,
    Movimiento as MovimientoDominio,
    Prestamo   as PrestamoDominio,
)
from werkzeug.security import generate_password_hash


# ══════════════════════════════════════════════════════════════════
# USUARIO
# ══════════════════════════════════════════════════════════════════

class UsuarioORM(db.Model):
    __tablename__ = "usuarios"

    id             = db.Column(db.Integer,     primary_key=True, autoincrement=True)
    nombre         = db.Column(db.String(120),  nullable=False)
    usuario        = db.Column(db.String(60),   nullable=False, unique=True, index=True)
    rol            = db.Column(db.String(40),   nullable=False)
    activo         = db.Column(db.Boolean,      nullable=False, default=True)
    password_hash  = db.Column(db.String(256),  nullable=False)

    # ── Conversión ────────────────────────────────────────────────
    def to_domain(self) -> UsuarioDominio:
        u = UsuarioDominio(
            id=self.id, nombre=self.nombre,
            usuario=self.usuario, rol=self.rol, activo=self.activo,
        )
        u._password_hash = self.password_hash
        return u

    @classmethod
    def from_domain(cls, u: UsuarioDominio) -> "UsuarioORM":
        orm = cls(
            nombre=u.nombre, usuario=u.usuario,
            rol=u.rol, activo=u.activo,
            password_hash=u._password_hash or "",
        )
        if u.id:
            orm.id = u.id
        return orm


# ══════════════════════════════════════════════════════════════════
# ELEMENTO
# ══════════════════════════════════════════════════════════════════

class ElementoORM(db.Model):
    __tablename__ = "elementos"

    id             = db.Column(db.Integer,    primary_key=True, autoincrement=True)
    id_equipo      = db.Column(db.String(20),  nullable=False, unique=True, index=True)
    id_serie       = db.Column(db.String(80),  nullable=False, default="")
    id_dispositivo = db.Column(db.String(36),  nullable=False, default="")
    nombre         = db.Column(db.String(120), nullable=False)
    categoria      = db.Column(db.String(40),  nullable=False, index=True)
    estado         = db.Column(db.String(40),  nullable=False, index=True)
    ubicacion      = db.Column(db.String(60),  nullable=False, index=True)

    def to_domain(self) -> ElementoDominio:
        return ElementoDominio(
            id=self.id, id_equipo=self.id_equipo,
            id_serie=self.id_serie, id_dispositivo=self.id_dispositivo,
            nombre=self.nombre, categoria=self.categoria,
            estado=self.estado, ubicacion=self.ubicacion,
        )

    @classmethod
    def from_domain(cls, e: ElementoDominio) -> "ElementoORM":
        orm = cls(
            id_equipo=e.id_equipo, id_serie=e.id_serie,
            id_dispositivo=e.id_dispositivo, nombre=e.nombre,
            categoria=e.categoria, estado=e.estado, ubicacion=e.ubicacion,
        )
        if e.id:
            orm.id = e.id
        return orm


# ══════════════════════════════════════════════════════════════════
# MOVIMIENTO
# ══════════════════════════════════════════════════════════════════

class MovimientoORM(db.Model):
    __tablename__ = "movimientos"

    id                 = db.Column(db.Integer,   primary_key=True, autoincrement=True)
    tipo               = db.Column(db.String(20), nullable=False, index=True)
    elemento           = db.Column(db.String(120),nullable=False)
    id_equipo          = db.Column(db.String(20), nullable=False, index=True)
    fecha              = db.Column(db.String(10), nullable=False, index=True)   # ISO YYYY-MM-DD
    responsable        = db.Column(db.String(120),nullable=False)
    ubicacion_origen   = db.Column(db.String(60), nullable=False, default="")
    ubicacion_destino  = db.Column(db.String(60), nullable=False, default="")
    obs                = db.Column(db.Text,        nullable=False, default="")

    def to_domain(self) -> MovimientoDominio:
        return MovimientoDominio(
            id=self.id, tipo=self.tipo, elemento=self.elemento,
            id_equipo=self.id_equipo, fecha=self.fecha,
            responsable=self.responsable,
            ubicacion_origen=self.ubicacion_origen,
            ubicacion_destino=self.ubicacion_destino,
            obs=self.obs,
        )

    @classmethod
    def from_domain(cls, m: MovimientoDominio) -> "MovimientoORM":
        orm = cls(
            tipo=m.tipo, elemento=m.elemento, id_equipo=m.id_equipo,
            fecha=m.fecha, responsable=m.responsable,
            ubicacion_origen=m.ubicacion_origen,
            ubicacion_destino=m.ubicacion_destino,
            obs=m.obs,
        )
        if m.id:
            orm.id = m.id
        return orm


# ══════════════════════════════════════════════════════════════════
# PRESTAMO
# ══════════════════════════════════════════════════════════════════

class PrestamoORM(db.Model):
    __tablename__ = "prestamos"

    id               = db.Column(db.Integer,    primary_key=True, autoincrement=True)
    elemento         = db.Column(db.String(120), nullable=False)
    id_equipo        = db.Column(db.String(20),  nullable=False, index=True)
    id_serie         = db.Column(db.String(80),  nullable=False, default="")
    id_dispositivo   = db.Column(db.String(36),  nullable=False, default="")
    recibe           = db.Column(db.String(120), nullable=False)
    entrega          = db.Column(db.String(120), nullable=False)
    autoriza         = db.Column(db.String(120), nullable=False)
    fecha_entrega    = db.Column(db.String(10),  nullable=False)
    fecha_devolucion = db.Column(db.String(10),  nullable=False)
    estado           = db.Column(db.String(20),  nullable=False, default="Pendiente", index=True)
    obs              = db.Column(db.Text,         nullable=False, default="")
    fecha_real       = db.Column(db.String(10),  nullable=True)
    estado_devolucion= db.Column(db.String(20),  nullable=True)

    def to_domain(self) -> PrestamoDominio:
        return PrestamoDominio(
            id=self.id, elemento=self.elemento,
            id_equipo=self.id_equipo, id_serie=self.id_serie,
            id_dispositivo=self.id_dispositivo,
            recibe=self.recibe, entrega=self.entrega, autoriza=self.autoriza,
            fecha_entrega=self.fecha_entrega, fecha_devolucion=self.fecha_devolucion,
            estado=self.estado, obs=self.obs,
            fecha_real=self.fecha_real, estado_devolucion=self.estado_devolucion,
        )

    @classmethod
    def from_domain(cls, p: PrestamoDominio) -> "PrestamoORM":
        orm = cls(
            elemento=p.elemento, id_equipo=p.id_equipo,
            id_serie=p.id_serie, id_dispositivo=p.id_dispositivo,
            recibe=p.recibe, entrega=p.entrega, autoriza=p.autoriza,
            fecha_entrega=p.fecha_entrega, fecha_devolucion=p.fecha_devolucion,
            estado=p.estado, obs=p.obs,
            fecha_real=p.fecha_real, estado_devolucion=p.estado_devolucion,
        )
        if p.id:
            orm.id = p.id
        return orm
