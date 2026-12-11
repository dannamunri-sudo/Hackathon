"""
repositories/usuario_repository.py – Repositorio de usuarios.

Siembra los usuarios iniciales con contraseñas hasheadas.
Cuando se conecte la BD, esta clase se reemplaza por una
implementación SQLAlchemy con la misma interfaz.
"""
from app.repositories.base_repository import InMemoryRepository
from app.models.usuario import Usuario


def _seed() -> list[Usuario]:
    """Datos iniciales con contraseñas hasheadas (nunca en texto plano)."""
    users = [
        Usuario(id=1, nombre="Luis Pérez",      usuario="admin",      rol="Administrador"),
        Usuario(id=2, nombre="Carlos Martínez", usuario="cmartinez",  rol="Encargado Inventario"),
        Usuario(id=3, nombre="Ana Rodríguez",   usuario="arodriguez", rol="Instructor"),
        Usuario(id=4, nombre="Pedro Gómez",     usuario="pgomez",     rol="Encargado Acopio"),
    ]
    passwords = {
        "admin":      "admin123",
        "cmartinez":  "inv2026",
        "arodriguez": "inst2026",
        "pgomez":     "acopio2026",
    }
    for u in users:
        u.set_password(passwords[u.usuario])
    return users


class UsuarioRepository(InMemoryRepository[Usuario]):

    def __init__(self):
        super().__init__(seed=_seed())

    def get_by_username(self, username: str) -> Usuario | None:
        return self.find_one(lambda u: u.usuario == username)

    def username_exists(self, username: str, exclude_id: int = -1) -> bool:
        return self.find_one(
            lambda u: u.usuario == username and u.id != exclude_id
        ) is not None
