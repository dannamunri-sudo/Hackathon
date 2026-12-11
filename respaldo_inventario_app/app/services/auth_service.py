"""
services/auth_service.py – Lógica de autenticación y autorización.

Responsabilidades:
  · Verificar credenciales contra la BD (o en memoria en modo demo)
  · Emitir y validar JWT
  · Controlar intentos fallidos (rate-limit en memoria, por proceso)
"""
import jwt
import datetime
from flask import current_app
from app.models.usuario import PERMISOS_ROL
from app.repositories.repo_factory import get_usuario_repo

# ── Control de intentos fallidos ─────────────────────────────────
_intentos: dict[str, dict] = {}
MAX_INTENTOS    = 5
BLOQUEO_MINUTOS = 15


def _registrar_fallo(username: str) -> None:
    entry = _intentos.setdefault(username, {"fallos": 0, "bloqueado_hasta": None})
    entry["fallos"] += 1
    if entry["fallos"] >= MAX_INTENTOS:
        entry["bloqueado_hasta"] = (
            datetime.datetime.utcnow()
            + datetime.timedelta(minutes=BLOQUEO_MINUTOS)
        )


def _esta_bloqueado(username: str) -> bool:
    entry = _intentos.get(username)
    if not entry:
        return False
    hasta = entry.get("bloqueado_hasta")
    if hasta and datetime.datetime.utcnow() < hasta:
        return True
    if hasta:
        _intentos.pop(username, None)
    return False


def _limpiar_intentos(username: str) -> None:
    _intentos.pop(username, None)


# ── Autenticación ─────────────────────────────────────────────────

def autenticar(username: str, password: str) -> tuple[str, dict]:
    """
    Verifica credenciales y devuelve (token_jwt, datos_usuario).
    Lanza ValueError con mensaje legible en caso de error.
    """
    if _esta_bloqueado(username):
        raise ValueError(
            f"Cuenta bloqueada por {BLOQUEO_MINUTOS} min "
            "tras demasiados intentos fallidos."
        )

    repo    = get_usuario_repo()
    usuario = repo.get_by_username(username)

    if not usuario or not usuario.check_password(password):
        _registrar_fallo(username)
        fallos    = _intentos.get(username, {}).get("fallos", 0)
        restantes = MAX_INTENTOS - fallos
        msg = "Usuario o contraseña incorrectos."
        if restantes <= 2:
            msg += f" Intentos restantes: {restantes}."
        raise ValueError(msg)

    if not usuario.activo:
        raise ValueError("Esta cuenta está desactivada.")

    _limpiar_intentos(username)
    token = _emitir_token(usuario)
    return token, usuario.to_dict()


def _emitir_token(usuario) -> str:
    secret  = current_app.config["JWT_SECRET"]
    exp_hrs = current_app.config["JWT_EXP_HOURS"]
    payload = {
        "sub":      usuario.id,
        "usr":      usuario.usuario,
        "nombre":   usuario.nombre,
        "rol":      usuario.rol,
        "permisos": PERMISOS_ROL.get(usuario.rol, []),
        "iat":      datetime.datetime.utcnow(),
        "exp":      datetime.datetime.utcnow() + datetime.timedelta(hours=exp_hrs),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


# ── Validación de token ───────────────────────────────────────────

def validar_token(token: str) -> dict:
    secret = current_app.config["JWT_SECRET"]
    return jwt.decode(token, secret, algorithms=["HS256"])
