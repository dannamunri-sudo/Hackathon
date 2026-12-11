"""
repositories/sql_elemento_repository.py – Repositorios SQL para
Elemento, Movimiento y Préstamo.

Misma interfaz pública que los repositorios en memoria.
"""
from app.database  import db
from app.models.db_models import ElementoORM, MovimientoORM, PrestamoORM
from app.models.elemento  import (
    Elemento, Movimiento, Prestamo, ID_PREFIJOS,
)


# ══════════════════════════════════════════════════════════════════
# ELEMENTO
# ══════════════════════════════════════════════════════════════════

class SqlElementoRepository:

    def get_all(self) -> list[Elemento]:
        return [r.to_domain() for r in ElementoORM.query.order_by(ElementoORM.id).all()]

    def get_by_id(self, id_: int) -> Elemento | None:
        r = ElementoORM.query.get(id_)
        return r.to_domain() if r else None

    def get_by_id_equipo(self, id_equipo: str) -> Elemento | None:
        r = ElementoORM.query.filter_by(id_equipo=id_equipo).first()
        return r.to_domain() if r else None

    def find(self, predicate) -> list[Elemento]:
        return [e for e in self.get_all() if predicate(e)]

    def find_one(self, predicate) -> Elemento | None:
        return next((e for e in self.get_all() if predicate(e)), None)

    def generar_id_equipo(self, categoria: str) -> str:
        prefijo = ID_PREFIJOS.get(categoria, "IT")
        # Consulta SQL eficiente: solo los id_equipo con ese prefijo
        filas = ElementoORM.query.filter(
            ElementoORM.id_equipo.like(f"{prefijo}-%")
        ).with_entities(ElementoORM.id_equipo).all()
        numeros = []
        for (eq_id,) in filas:
            partes = eq_id.split("-")
            if len(partes) == 2 and partes[1].isdigit():
                numeros.append(int(partes[1]))
        siguiente = max(numeros, default=0) + 1
        return f"{prefijo}-{siguiente:03d}"

    def add(self, entity: Elemento) -> Elemento:
        orm = ElementoORM.from_domain(entity)
        db.session.add(orm)
        db.session.commit()
        entity.id = orm.id
        return entity

    def update(self, entity: Elemento) -> Elemento:
        orm = ElementoORM.query.get(entity.id)
        if not orm:
            raise LookupError(f"Elemento {entity.id} no encontrado.")
        orm.id_equipo      = entity.id_equipo
        orm.id_serie       = entity.id_serie
        orm.id_dispositivo = entity.id_dispositivo
        orm.nombre         = entity.nombre
        orm.categoria      = entity.categoria
        orm.estado         = entity.estado
        orm.ubicacion      = entity.ubicacion
        db.session.commit()
        return entity

    def delete(self, id_: int) -> bool:
        orm = ElementoORM.query.get(id_)
        if not orm:
            return False
        db.session.delete(orm)
        db.session.commit()
        return True


# ══════════════════════════════════════════════════════════════════
# MOVIMIENTO
# ══════════════════════════════════════════════════════════════════

class SqlMovimientoRepository:

    def get_all(self) -> list[Movimiento]:
        return [r.to_domain() for r in MovimientoORM.query.order_by(MovimientoORM.id).all()]

    def add(self, entity: Movimiento) -> Movimiento:
        orm = MovimientoORM.from_domain(entity)
        db.session.add(orm)
        db.session.commit()
        entity.id = orm.id
        return entity


# ══════════════════════════════════════════════════════════════════
# PRESTAMO
# ══════════════════════════════════════════════════════════════════

class SqlPrestamoRepository:

    def get_all(self) -> list[Prestamo]:
        return [r.to_domain() for r in PrestamoORM.query.order_by(PrestamoORM.id).all()]

    def get_by_id(self, id_: int) -> Prestamo | None:
        r = PrestamoORM.query.get(id_)
        return r.to_domain() if r else None

    def get_pendientes(self) -> list[Prestamo]:
        return [
            r.to_domain()
            for r in PrestamoORM.query.filter_by(estado="Pendiente").all()
        ]

    def add(self, entity: Prestamo) -> Prestamo:
        orm = PrestamoORM.from_domain(entity)
        db.session.add(orm)
        db.session.commit()
        entity.id = orm.id
        return entity

    def update(self, entity: Prestamo) -> Prestamo:
        orm = PrestamoORM.query.get(entity.id)
        if not orm:
            raise LookupError(f"Préstamo {entity.id} no encontrado.")
        orm.estado             = entity.estado
        orm.fecha_real         = entity.fecha_real
        orm.estado_devolucion  = entity.estado_devolucion
        db.session.commit()
        return entity
