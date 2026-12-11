"""
repositories/elemento_repository.py – Repositorios de elementos,
movimientos y préstamos.

Los tres comparten el mismo módulo porque están estrechamente
relacionados y se reemplazarán juntos al conectar la BD.
"""
from app.repositories.base_repository import InMemoryRepository
from app.models.elemento import (
    Elemento, Movimiento, Prestamo,
    ID_PREFIJOS,
)


# ── Datos de semilla ──────────────────────────────────────────────

def _seed_elementos() -> list[Elemento]:
    return [
        Elemento(id=1,  id_equipo="EQ-001", id_serie="SN-HP2024-001",  id_dispositivo="4A7F3B2E-19D0-4C8A-B3E1-0A5D92F7C310", nombre="Portátil HP ProBook",   categoria="Equipo",      estado="Disponible",    ubicacion="608"),
        Elemento(id=2,  id_equipo="EQ-002", id_serie="SN-HP2024-002",  id_dispositivo="9C1D4E6F-3B72-4F1A-A8D0-7E2C50B8F941", nombre="Portátil HP ProBook",   categoria="Equipo",      estado="Prestado",      ubicacion="608"),
        Elemento(id=3,  id_equipo="EQ-003", id_serie="SN-OSC2023-001", id_dispositivo="",                                     nombre="Osciloscopio Digital",  categoria="Equipo",      estado="Disponible",    ubicacion="608"),
        Elemento(id=4,  id_equipo="EQ-004", id_serie="SN-CSC2022-001", id_dispositivo="",                                     nombre="Switch 24p Cisco",      categoria="Equipo",      estado="Mantenimiento", ubicacion="Taller Redes"),
        Elemento(id=5,  id_equipo="HE-001", id_serie="SN-BSH2023-001", id_dispositivo="",                                     nombre="Taladro Bosch",         categoria="Herramienta", estado="Disponible",    ubicacion="609"),
        Elemento(id=6,  id_equipo="HE-002", id_serie="",               id_dispositivo="",                                     nombre="Crimpeadora RJ45",      categoria="Herramienta", estado="Disponible",    ubicacion="Taller Redes"),
        Elemento(id=7,  id_equipo="KT-001", id_serie="",               id_dispositivo="",                                     nombre="Kit de Redes Cat6",     categoria="Kit",         estado="Disponible",    ubicacion="Taller Redes"),
        Elemento(id=8,  id_equipo="KT-002", id_serie="",               id_dispositivo="",                                     nombre="Kit de Redes Cat6",     categoria="Kit",         estado="Prestado",      ubicacion="Taller Redes"),
        Elemento(id=9,  id_equipo="MA-001", id_serie="",               id_dispositivo="",                                     nombre="Cable UTP Cat6 (rollo)",categoria="Material",    estado="Disponible",    ubicacion="Centro Acopio"),
        Elemento(id=10, id_equipo="CN-001", id_serie="",               id_dispositivo="",                                     nombre="Conector RJ45 (caja)",  categoria="Consumible",  estado="Disponible",    ubicacion="Centro Acopio"),
    ]

def _seed_movimientos() -> list[Movimiento]:
    return [
        Movimiento(id=1, tipo="Ingreso",   elemento="Portátil HP ProBook",    id_equipo="EQ-001", fecha="2026-12-05", responsable="Luis Pérez",      ubicacion_origen="",              ubicacion_destino="608",           obs=""),
        Movimiento(id=2, tipo="Ingreso",   elemento="Portátil HP ProBook",    id_equipo="EQ-002", fecha="2026-12-05", responsable="Luis Pérez",      ubicacion_origen="",              ubicacion_destino="608",           obs=""),
        Movimiento(id=3, tipo="Salida",    elemento="Cable UTP Cat6 (rollo)", id_equipo="MA-001", fecha="2026-12-06", responsable="Carlos Martínez", ubicacion_origen="Centro Acopio", ubicacion_destino="608",           obs="Ficha 2847901"),
        Movimiento(id=4, tipo="Préstamo",  elemento="Kit de Redes Cat6",      id_equipo="KT-002", fecha="2026-12-08", responsable="Ana Rodríguez",   ubicacion_origen="Taller Redes",  ubicacion_destino="",              obs=""),
        Movimiento(id=5, tipo="Ingreso",   elemento="Conector RJ45 (caja)",   id_equipo="CN-001", fecha="2026-12-10", responsable="Luis Pérez",      ubicacion_origen="",              ubicacion_destino="Centro Acopio", obs=""),
    ]

def _seed_prestamos() -> list[Prestamo]:
    return [
        Prestamo(id=1, elemento="Kit de Redes Cat6",    id_equipo="KT-002", id_serie="",             id_dispositivo="",                                     recibe="Ana Rodríguez",  entrega="Luis Pérez",      autoriza="Carlos Martínez", fecha_entrega="2026-12-08", fecha_devolucion="2026-12-15", estado="Pendiente"),
        Prestamo(id=2, elemento="Portátil HP ProBook",  id_equipo="EQ-002", id_serie="SN-HP2024-002", id_dispositivo="9C1D4E6F-3B72-4F1A-A8D0-7E2C50B8F941", recibe="Pedro Gómez",    entrega="Carlos Martínez", autoriza="Luis Pérez",      fecha_entrega="2026-12-09", fecha_devolucion="2026-12-16", estado="Pendiente"),
    ]


# ── Repositorios ──────────────────────────────────────────────────

class ElementoRepository(InMemoryRepository[Elemento]):

    def __init__(self):
        super().__init__(seed=_seed_elementos())

    def generar_id_equipo(self, categoria: str) -> str:
        prefijo = ID_PREFIJOS.get(categoria, "IT")
        usados = [
            int(e.id_equipo.split("-")[1])
            for e in self._store
            if e.id_equipo.startswith(prefijo + "-")
            and e.id_equipo.split("-")[1].isdigit()
        ]
        siguiente = max(usados, default=0) + 1
        return f"{prefijo}-{siguiente:03d}"

    def get_by_id_equipo(self, id_equipo: str) -> Elemento | None:
        return self.find_one(lambda e: e.id_equipo == id_equipo)


class MovimientoRepository(InMemoryRepository[Movimiento]):
    def __init__(self):
        super().__init__(seed=_seed_movimientos())


class PrestamoRepository(InMemoryRepository[Prestamo]):
    def __init__(self):
        super().__init__(seed=_seed_prestamos())

    def get_pendientes(self) -> list[Prestamo]:
        return self.find(lambda p: p.estado == "Pendiente")
