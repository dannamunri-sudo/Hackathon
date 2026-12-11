"""
api/elemento_routes.py – Endpoints de inventario y usuarios.

Todos los endpoints requieren JWT válido.
La eliminación y la gestión de usuarios requieren rol Administrador.
"""
from flask import Blueprint, request, jsonify, g
from app.api.decorators      import login_required, roles_required
from app.services             import elemento_service

elemento_bp = Blueprint("elementos", __name__)


def _ok(data, status=200):
    return jsonify({"ok": True, "data": data}), status

def _err(msg, status=400):
    return jsonify({"ok": False, "error": msg}), status


# ══════════════════ INVENTARIO ════════════════════════════════════

@elemento_bp.route("/elementos", methods=["GET"])
@login_required
def listar():
    return _ok(elemento_service.listar_elementos())


@elemento_bp.route("/elementos/<int:id_>", methods=["GET"])
@login_required
def obtener(id_):
    try:
        return _ok(elemento_service.obtener_elemento(id_))
    except LookupError as e:
        return _err(str(e), 404)


@elemento_bp.route("/elementos", methods=["POST"])
@login_required
@roles_required("Administrador", "Encargado Inventario")
def crear():
    data = request.get_json(silent=True) or {}
    try:
        return _ok(elemento_service.crear_elemento(data, g.usuario["rol"]), 201)
    except (ValueError, LookupError) as e:
        return _err(str(e))


@elemento_bp.route("/elementos/<int:id_>", methods=["PUT"])
@login_required
@roles_required("Administrador", "Encargado Inventario")
def actualizar(id_):
    data = request.get_json(silent=True) or {}
    try:
        return _ok(elemento_service.actualizar_elemento(id_, data, g.usuario["rol"]))
    except LookupError as e:
        return _err(str(e), 404)
    except (ValueError, PermissionError) as e:
        return _err(str(e), 403 if isinstance(e, PermissionError) else 400)


@elemento_bp.route("/elementos/<int:id_>", methods=["DELETE"])
@login_required
@roles_required("Administrador")
def eliminar(id_):
    try:
        elemento_service.eliminar_elemento(id_, g.usuario["rol"])
        return _ok({"mensaje": "Elemento eliminado."})
    except LookupError as e:
        return _err(str(e), 404)
    except PermissionError as e:
        return _err(str(e), 403)


# ══════════════════ USUARIOS ══════════════════════════════════════

@elemento_bp.route("/usuarios", methods=["GET"])
@login_required
@roles_required("Administrador")
def listar_usuarios():
    return _ok(elemento_service.listar_usuarios())


@elemento_bp.route("/usuarios", methods=["POST"])
@login_required
@roles_required("Administrador")
def crear_usuario():
    data = request.get_json(silent=True) or {}
    try:
        return _ok(elemento_service.crear_usuario(data), 201)
    except ValueError as e:
        return _err(str(e))


@elemento_bp.route("/usuarios/<int:id_>", methods=["PUT"])
@login_required
@roles_required("Administrador")
def actualizar_usuario(id_):
    data = request.get_json(silent=True) or {}
    try:
        return _ok(elemento_service.actualizar_usuario(id_, data))
    except LookupError as e:
        return _err(str(e), 404)
    except ValueError as e:
        return _err(str(e))
