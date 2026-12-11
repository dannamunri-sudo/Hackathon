"""
services/elemento_service.py – Lógica de negocio para elementos y usuarios.
Usa repo_factory: no importa ninguna implementación concreta de repositorio.
"""
from app.models.elemento import Elemento
from app.models.usuario  import Usuario
from app.repositories.repo_factory import get_elemento_repo, get_usuario_repo


# ── Elementos ─────────────────────────────────────────────────────

def listar_elementos() -> list[dict]:
    return [e.to_dict() for e in get_elemento_repo().get_all()]


def obtener_elemento(id_: int) -> dict:
    el = get_elemento_repo().get_by_id(id_)
    if not el:
        raise LookupError(f"Elemento {id_} no encontrado.")
    return el.to_dict()


def crear_elemento(data: dict, rol_usuario: str) -> dict:
    repo = get_elemento_repo()
    el = Elemento(
        id=0,
        nombre=         data.get("nombre", "").strip(),
        categoria=      data.get("categoria", ""),
        estado=         data.get("estado", "Disponible"),
        ubicacion=      data.get("ubicacion", ""),
        id_equipo=      data.get("id_equipo", "").strip(),
        id_serie=       data.get("id_serie",  "").strip(),
        id_dispositivo= data.get("id_dispositivo", "").strip(),
    )
    el.validar()
    if not el.id_equipo:
        el.id_equipo = repo.generar_id_equipo(el.categoria)
    repo.add(el)
    return el.to_dict()


def actualizar_elemento(id_: int, data: dict, rol_usuario: str) -> dict:
    repo = get_elemento_repo()
    el = repo.get_by_id(id_)
    if not el:
        raise LookupError(f"Elemento {id_} no encontrado.")

    el.nombre         = data.get("nombre",         el.nombre).strip()
    el.categoria      = data.get("categoria",      el.categoria)
    el.estado         = data.get("estado",         el.estado)
    el.ubicacion      = data.get("ubicacion",      el.ubicacion)
    el.id_serie       = data.get("id_serie",       el.id_serie).strip()
    el.id_dispositivo = data.get("id_dispositivo", el.id_dispositivo).strip()
    if rol_usuario == "Administrador" and data.get("id_equipo"):
        el.id_equipo = data["id_equipo"].strip()

    el.validar()
    repo.update(el)
    return el.to_dict()


def eliminar_elemento(id_: int, rol_usuario: str) -> None:
    if rol_usuario != "Administrador":
        raise PermissionError("Solo el Administrador puede eliminar elementos.")
    if not get_elemento_repo().delete(id_):
        raise LookupError(f"Elemento {id_} no encontrado.")


# ── Usuarios ──────────────────────────────────────────────────────

def listar_usuarios() -> list[dict]:
    return [u.to_dict() for u in get_usuario_repo().get_all()]


def crear_usuario(data: dict) -> dict:
    repo = get_usuario_repo()
    u = Usuario(
        id=0,
        nombre=  data.get("nombre",  "").strip(),
        usuario= data.get("usuario", "").strip(),
        rol=     data.get("rol",     ""),
    )
    u.validar()
    if not data.get("pass"):
        raise ValueError("La contraseña es obligatoria.")
    if repo.username_exists(u.usuario):
        raise ValueError(f"El usuario '{u.usuario}' ya existe.")
    u.set_password(data["pass"])
    repo.add(u)
    return u.to_dict()


def actualizar_usuario(id_: int, data: dict) -> dict:
    repo = get_usuario_repo()
    u = repo.get_by_id(id_)
    if not u:
        raise LookupError(f"Usuario {id_} no encontrado.")
    u.nombre  = data.get("nombre",  u.nombre).strip()
    u.usuario = data.get("usuario", u.usuario).strip()
    u.rol     = data.get("rol",     u.rol)
    if "activo" in data:
        u.activo = bool(data["activo"])
    u.validar()
    if repo.username_exists(u.usuario, exclude_id=id_):
        raise ValueError(f"El usuario '{u.usuario}' ya existe.")
    repo.update(u)
    return u.to_dict()
