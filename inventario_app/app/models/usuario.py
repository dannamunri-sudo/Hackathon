"""
models/usuario.py – Entidad de dominio Usuario.

Responsabilidad: representar un usuario y sus reglas de negocio
internas (hash de contraseña, verificación). Sin dependencias de BD.
"""
from dataclasses import dataclass, field
from typing import Optional
from werkzeug.security import generate_password_hash, check_password_hash


# Roles disponibles en el sistema
ROLES = {
    "Administrador",
    "Encargado Inventario",
    "Encargado Acopio",
    "Instructor",
}

# Permisos por rol: qué secciones puede ver cada uno
PERMISOS_ROL: dict[str, list[str]] = {
    "Administrador":         ["dashboard","inventario","ingresos","salidas",
                              "prestamos","devoluciones","historial","reportes",
                              "usuarios","config"],
    "Encargado Inventario":  ["dashboard","inventario","ingresos","historial"],
    "Encargado Acopio":      ["dashboard","prestamos","devoluciones","historial"],
    "Instructor":            ["dashboard","inventario","salidas","historial"],
}


@dataclass
class Usuario:
    id:             int
    nombre:         str
    usuario:        str           # username único
    rol:            str
    activo:         bool          = True
    _password_hash: Optional[str] = field(default=None, repr=False)

    # ── Contraseña ────────────────────────────────────────────────
    def set_password(self, plain: str) -> None:
        """Almacena el hash; nunca la contraseña en texto plano."""
        if not plain:
            raise ValueError("La contraseña no puede estar vacía.")
        self._password_hash = generate_password_hash(plain)

    def check_password(self, plain: str) -> bool:
        if not self._password_hash:
            return False
        return check_password_hash(self._password_hash, plain)

    # ── Validación ────────────────────────────────────────────────
    def validar(self) -> None:
        if not self.nombre.strip():
            raise ValueError("El nombre es obligatorio.")
        if not self.usuario.strip():
            raise ValueError("El nombre de usuario es obligatorio.")
        if self.rol not in ROLES:
            raise ValueError(f"Rol inválido: {self.rol}.")

    # ── Serialización ─────────────────────────────────────────────
    def to_dict(self, incluir_hash: bool = False) -> dict:
        d = {
            "id":      self.id,
            "nombre":  self.nombre,
            "usuario": self.usuario,
            "rol":     self.rol,
            "activo":  self.activo,
            "permisos": PERMISOS_ROL.get(self.rol, []),
        }
        if incluir_hash:
            d["_password_hash"] = self._password_hash
        return d
