"""
repositories/repo_factory.py – Fábrica de repositorios.

Devuelve la implementación correcta según el flag USO_BD de la config.

  USO_BD = False → SQLAlchemy (BD real)
  USO_BD = True  → En memoria (demo, sin instalación)

Los servicios llaman a get_*_repo() y nunca importan
directamente una implementación concreta.
"""
from flask import current_app


def _usar_bd() -> bool:
    """True si se debe usar BD real (USO_BD=false en config)."""
    return not current_app.config.get("USO_BD", True)


# ── Usuarios ──────────────────────────────────────────────────────

_mem_usuario_repo = None   # singleton en memoria

def get_usuario_repo():
    global _mem_usuario_repo
    if _usar_bd():
        from app.repositories.sql_usuario_repository import SqlUsuarioRepository
        return SqlUsuarioRepository()
    # En memoria: singleton para mantener estado entre requests
    if _mem_usuario_repo is None:
        from app.repositories.usuario_repository import UsuarioRepository
        _mem_usuario_repo = UsuarioRepository()
    return _mem_usuario_repo


# ── Elementos ─────────────────────────────────────────────────────

_mem_elemento_repo   = None
_mem_movimiento_repo = None
_mem_prestamo_repo   = None

def get_elemento_repo():
    global _mem_elemento_repo
    if _usar_bd():
        from app.repositories.sql_elemento_repository import SqlElementoRepository
        return SqlElementoRepository()
    if _mem_elemento_repo is None:
        from app.repositories.elemento_repository import ElementoRepository
        _mem_elemento_repo = ElementoRepository()
    return _mem_elemento_repo

def get_movimiento_repo():
    global _mem_movimiento_repo
    if _usar_bd():
        from app.repositories.sql_elemento_repository import SqlMovimientoRepository
        return SqlMovimientoRepository()
    if _mem_movimiento_repo is None:
        from app.repositories.elemento_repository import MovimientoRepository
        _mem_movimiento_repo = MovimientoRepository()
    return _mem_movimiento_repo

def get_prestamo_repo():
    global _mem_prestamo_repo
    if _usar_bd():
        from app.repositories.sql_elemento_repository import SqlPrestamoRepository
        return SqlPrestamoRepository()
    if _mem_prestamo_repo is None:
        from app.repositories.elemento_repository import PrestamoRepository
        _mem_prestamo_repo = PrestamoRepository()
    return _mem_prestamo_repo
