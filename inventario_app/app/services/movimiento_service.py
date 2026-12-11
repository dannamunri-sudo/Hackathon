"""
services/movimiento_service.py – Lógica de negocio para ingresos,
salidas, préstamos, devoluciones y consulta de movimientos.
Usa repo_factory: sin acoplamientos a implementaciones concretas.
"""
from app.models.elemento import Movimiento, Prestamo
from app.repositories.repo_factory import (
    get_elemento_repo,
    get_movimiento_repo,
    get_prestamo_repo,
)


# ── Helper interno ────────────────────────────────────────────────

def _mov(tipo, elemento, id_equipo, fecha, responsable,
         ub_origen="", ub_destino="", obs="") -> Movimiento:
    m = Movimiento(
        id=0, tipo=tipo, elemento=elemento, id_equipo=id_equipo,
        fecha=fecha, responsable=responsable,
        ubicacion_origen=ub_origen, ubicacion_destino=ub_destino, obs=obs,
    )
    get_movimiento_repo().add(m)
    return m


# ── Movimientos / historial ───────────────────────────────────────

def listar_movimientos() -> list[dict]:
    return [m.to_dict() for m in get_movimiento_repo().get_all()]


# ── Ingresos ──────────────────────────────────────────────────────

def registrar_ingreso(data: dict, responsable_sesion: str) -> dict:
    """Crea una nueva unidad física y registra el movimiento de entrada."""
    from app.services.elemento_service import crear_elemento

    elemento = crear_elemento(
        {
            "nombre":         data.get("nombre", ""),
            "categoria":      data.get("categoria", ""),
            "ubicacion":      data.get("ubicacion", ""),
            "id_serie":       data.get("id_serie", ""),
            "id_dispositivo": data.get("id_dispositivo", ""),
            "estado":         "Disponible",
        },
        rol_usuario=responsable_sesion,
    )

    mov = _mov(
        tipo="Ingreso",
        elemento=elemento["nombre"],
        id_equipo=elemento["id_equipo"],
        fecha=data.get("fecha", ""),
        responsable=data.get("responsable", responsable_sesion),
        ub_destino=elemento["ubicacion"],
        obs=data.get("obs", ""),
    )
    return {"elemento": elemento, "movimiento": mov.to_dict()}


# ── Salidas ───────────────────────────────────────────────────────

def registrar_salida(data: dict, responsable_sesion: str) -> dict:
    repo = get_elemento_repo()
    el = repo.get_by_id(int(data.get("elemento_id", 0)))
    if not el:
        raise LookupError("Elemento no encontrado.")
    if el.estado != "Disponible":
        raise ValueError(f"El elemento no está disponible (estado: {el.estado}).")

    el.estado = "Dado de baja"
    repo.update(el)

    mov = _mov(
        tipo="Salida",
        elemento=el.nombre,
        id_equipo=el.id_equipo,
        fecha=data.get("fecha", ""),
        responsable=data.get("solicitante", responsable_sesion),
        ub_origen=el.ubicacion,
        obs=f"Ficha {data.get('ficha','')} – {data.get('finalidad','')}",
    )
    return mov.to_dict()


# ── Préstamos ─────────────────────────────────────────────────────

def listar_prestamos() -> list[dict]:
    return [p.to_dict() for p in get_prestamo_repo().get_all()]


def registrar_prestamo(data: dict, responsable_sesion: str) -> dict:
    repo_el  = get_elemento_repo()
    repo_pre = get_prestamo_repo()

    el = repo_el.get_by_id(int(data.get("elemento_id", 0)))
    if not el:
        raise LookupError("Elemento no encontrado.")
    if el.estado != "Disponible":
        raise ValueError(f"El elemento no está disponible (estado: {el.estado}).")

    pre = Prestamo(
        id=0,
        elemento=el.nombre, id_equipo=el.id_equipo,
        id_serie=el.id_serie, id_dispositivo=el.id_dispositivo,
        recibe=   data.get("recibe",   ""),
        entrega=  data.get("entrega",  ""),
        autoriza= data.get("autoriza", ""),
        fecha_entrega=   data.get("fecha_entrega", ""),
        fecha_devolucion=data.get("fecha_devolucion", ""),
        obs=data.get("obs", ""),
    )
    pre.validar()

    el.estado = "Prestado"
    repo_el.update(el)
    repo_pre.add(pre)

    _mov(
        tipo="Préstamo",
        elemento=el.nombre, id_equipo=el.id_equipo,
        fecha=pre.fecha_entrega, responsable=pre.recibe,
        ub_origen=el.ubicacion, obs=pre.obs,
    )
    return pre.to_dict()


# ── Devoluciones ──────────────────────────────────────────────────

def registrar_devolucion(data: dict, responsable_sesion: str) -> dict:
    repo_el  = get_elemento_repo()
    repo_pre = get_prestamo_repo()

    pre = repo_pre.get_by_id(int(data.get("prestamo_id", 0)))
    if not pre:
        raise LookupError("Préstamo no encontrado.")
    if pre.estado != "Pendiente":
        raise ValueError("Este préstamo ya fue cerrado.")

    estado_elem = data.get("estado_elemento", "Disponible")
    pre.estado             = "Devuelto"
    pre.fecha_real         = data.get("fecha_real", "")
    pre.estado_devolucion  = estado_elem
    repo_pre.update(pre)

    el = repo_el.get_by_id_equipo(pre.id_equipo)
    if el:
        el.estado = (
            "Dado de baja"   if estado_elem == "Pérdida"
            else "Mantenimiento" if estado_elem == "Dañado"
            else "Disponible"
        )
        repo_el.update(el)

    _mov(
        tipo="Devolución",
        elemento=pre.elemento, id_equipo=pre.id_equipo,
        fecha=pre.fecha_real, responsable=pre.recibe,
        ub_destino=el.ubicacion if el else "",
        obs=data.get("obs", ""),
    )
    return pre.to_dict()
