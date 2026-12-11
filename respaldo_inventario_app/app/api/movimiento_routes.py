"""
api/movimiento_routes.py – Endpoints de ingresos, salidas,
préstamos, devoluciones y consulta de movimientos/historial.
"""
from flask import Blueprint, request, jsonify, g
from app.api.decorators       import login_required, roles_required
from app.services              import movimiento_service

movimiento_bp = Blueprint("movimientos", __name__)


def _ok(data, status=200):
    return jsonify({"ok": True, "data": data}), status

def _err(msg, status=400):
    return jsonify({"ok": False, "error": msg}), status


# ══════════════════ MOVIMIENTOS / HISTORIAL ═══════════════════════

@movimiento_bp.route("/movimientos", methods=["GET"])
@login_required
def listar_movimientos():
    return _ok(movimiento_service.listar_movimientos())


# ══════════════════ INGRESOS ══════════════════════════════════════

@movimiento_bp.route("/ingresos", methods=["POST"])
@login_required
@roles_required("Administrador", "Encargado Inventario")
def registrar_ingreso():
    data = request.get_json(silent=True) or {}
    try:
        resultado = movimiento_service.registrar_ingreso(data, g.usuario["nombre"])
        return _ok(resultado, 201)
    except (ValueError, LookupError) as e:
        return _err(str(e))


# ══════════════════ SALIDAS ═══════════════════════════════════════

@movimiento_bp.route("/salidas", methods=["POST"])
@login_required
@roles_required("Administrador", "Instructor", "Encargado Inventario")
def registrar_salida():
    data = request.get_json(silent=True) or {}
    try:
        return _ok(movimiento_service.registrar_salida(data, g.usuario["nombre"]), 201)
    except (ValueError, LookupError) as e:
        return _err(str(e))


# ══════════════════ PRÉSTAMOS ═════════════════════════════════════

@movimiento_bp.route("/prestamos", methods=["GET"])
@login_required
def listar_prestamos():
    return _ok(movimiento_service.listar_prestamos())


@movimiento_bp.route("/prestamos", methods=["POST"])
@login_required
@roles_required("Administrador", "Encargado Acopio")
def registrar_prestamo():
    data = request.get_json(silent=True) or {}
    try:
        return _ok(movimiento_service.registrar_prestamo(data, g.usuario["nombre"]), 201)
    except (ValueError, LookupError) as e:
        return _err(str(e))


# ══════════════════ DEVOLUCIONES ══════════════════════════════════

@movimiento_bp.route("/devoluciones", methods=["POST"])
@login_required
@roles_required("Administrador", "Encargado Acopio")
def registrar_devolucion():
    data = request.get_json(silent=True) or {}
    try:
        return _ok(movimiento_service.registrar_devolucion(data, g.usuario["nombre"]), 201)
    except (ValueError, LookupError) as e:
        return _err(str(e))
