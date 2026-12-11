"""
api/decorators.py – Decoradores de autenticación y autorización.

@login_required  → extrae y valida el JWT del header Authorization.
@roles_required  → verifica que el rol del token esté en la lista permitida.

El token llega como:  Authorization: Bearer <token>
"""
import functools
import jwt
from flask import request, jsonify, g
from app.services.auth_service import validar_token


def login_required(fn):
    """Verifica que la petición lleve un JWT válido y lo expone en g.usuario."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"ok": False, "error": "Token no proporcionado."}), 401

        token = auth_header.split(" ", 1)[1]
        try:
            payload = validar_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"ok": False, "error": "Sesión expirada. Vuelve a iniciar sesión."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"ok": False, "error": "Token inválido."}), 401

        g.usuario = payload   # disponible en la vista como g.usuario["rol"], etc.
        return fn(*args, **kwargs)
    return wrapper


def roles_required(*roles: str):
    """
    Verifica que el rol del usuario autenticado esté en la lista.
    Debe usarse después de @login_required.

    Uso:
        @login_required
        @roles_required("Administrador", "Encargado Inventario")
        def mi_vista(): ...
    """
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            rol_actual = getattr(g, "usuario", {}).get("rol", "")
            if rol_actual not in roles:
                return jsonify({
                    "ok": False,
                    "error": f"Acceso denegado. Rol requerido: {', '.join(roles)}."
                }), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
