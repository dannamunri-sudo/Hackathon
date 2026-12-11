"""
api/auth_routes.py – Endpoints de autenticación.

POST /api/auth/login   → credenciales → JWT
POST /api/auth/logout  → (el cliente descarta el token; sin estado en servidor)
GET  /api/auth/me      → datos del usuario autenticado
"""
from flask import Blueprint, request, jsonify, g
from app.services  import auth_service
from app.api.decorators import login_required

auth_bp = Blueprint("auth", __name__)


def _ok(data: dict, status: int = 200):
    return jsonify({"ok": True, **data}), status


def _err(msg: str, status: int = 400):
    return jsonify({"ok": False, "error": msg}), status


# ── Login ─────────────────────────────────────────────────────────

@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Body JSON: { "usuario": "...", "pass": "..." }
    Respuesta: { ok, token, usuario: {...} }
    """
    body = request.get_json(silent=True) or {}
    username = (body.get("usuario") or "").strip()
    password = body.get("pass") or ""

    if not username or not password:
        return _err("Usuario y contraseña son obligatorios.")

    try:
        token, usuario_dict = auth_service.autenticar(username, password)
    except ValueError as e:
        return _err(str(e), 401)

    return _ok({"token": token, "usuario": usuario_dict})


# ── Logout ────────────────────────────────────────────────────────

@auth_bp.route("/logout", methods=["POST"])
def logout():
    """
    JWT es stateless; el cliente simplemente descarta el token.
    Este endpoint existe para que el frontend pueda hacer una llamada
    formal de cierre y el servidor pueda (en el futuro) invalidar
    tokens en una blocklist si se implementa.
    """
    return _ok({"mensaje": "Sesión cerrada."})


# ── Perfil del usuario actual ─────────────────────────────────────

@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    """Devuelve los datos del usuario extraídos del token."""
    return _ok({"usuario": g.usuario})
