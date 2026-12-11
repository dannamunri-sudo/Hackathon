"""
repositories/base_repository.py – Repositorio genérico en memoria.

Define la interfaz CRUD que cualquier implementación de BD debe respetar.
Cuando se integre SQLAlchemy / otro ORM, se reemplaza esta clase
manteniendo el mismo contrato público.
"""
from typing import TypeVar, Generic, Optional, List, Callable

T = TypeVar("T")


class InMemoryRepository(Generic[T]):
    """
    Repositorio en memoria con auto-incremento de ID.
    Asume que cada entidad tiene un campo `id: int`.
    """

    def __init__(self, seed: Optional[List[T]] = None):
        self._store: List[T] = list(seed or [])
        # El siguiente ID es el máximo actual + 1
        self._next_id: int = max((e.id for e in self._store), default=0) + 1

    # ── Consultas ─────────────────────────────────────────────────

    def get_all(self) -> List[T]:
        return list(self._store)

    def get_by_id(self, id_: int) -> Optional[T]:
        return next((e for e in self._store if e.id == id_), None)

    def find(self, predicate: Callable[[T], bool]) -> List[T]:
        return [e for e in self._store if predicate(e)]

    def find_one(self, predicate: Callable[[T], bool]) -> Optional[T]:
        return next((e for e in self._store if predicate(e)), None)

    # ── Escritura ─────────────────────────────────────────────────

    def add(self, entity: T) -> T:
        entity.id = self._next_id
        self._next_id += 1
        self._store.append(entity)
        return entity

    def update(self, entity: T) -> T:
        idx = next((i for i, e in enumerate(self._store) if e.id == entity.id), -1)
        if idx < 0:
            raise LookupError(f"Entidad con id={entity.id} no encontrada.")
        self._store[idx] = entity
        return entity

    def delete(self, id_: int) -> bool:
        before = len(self._store)
        self._store = [e for e in self._store if e.id != id_]
        return len(self._store) < before
