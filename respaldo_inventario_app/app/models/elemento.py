"""
models/elemento.py – Entidades de dominio Elemento, Movimiento y Prestamo.

Cada fila = 1 unidad física. Sin campo "cantidad".
"""
from dataclasses import dataclass, field
from typing import Optional
import re

UUID_RE = re.compile(
    r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
    re.IGNORECASE
)

CATEGORIAS  = {"Equipo", "Herramienta", "Kit", "Material", "Consumible"}
ESTADOS     = {"Disponible", "Prestado", "Mantenimiento", "Dado de baja"}
UBICACIONES = {"608", "609", "Taller Redes", "Centro Acopio"}

TIPOS_MOVIMIENTO = {"Ingreso", "Salida", "Préstamo", "Devolución"}
ESTADOS_DEVOLUCION = {"Disponible", "Dañado", "Pérdida"}

ID_PREFIJOS = {
    "Equipo":      "EQ",
    "Herramienta": "HE",
    "Kit":         "KT",
    "Material":    "MA",
    "Consumible":  "CN",
}


@dataclass
class Elemento:
    id:             int
    nombre:         str
    categoria:      str
    estado:         str
    ubicacion:      str
    id_equipo:      str           = ""   # generado automáticamente si se omite
    id_serie:       str           = ""   # opcional
    id_dispositivo: str           = ""   # UUID Windows, opcional

    def validar(self) -> None:
        if not self.nombre.strip():
            raise ValueError("El nombre es obligatorio.")
        if self.categoria not in CATEGORIAS:
            raise ValueError(f"Categoría inválida: {self.categoria}.")
        if self.estado not in ESTADOS:
            raise ValueError(f"Estado inválido: {self.estado}.")
        if self.ubicacion not in UBICACIONES:
            raise ValueError(f"Ubicación inválida: {self.ubicacion}.")
        if self.id_dispositivo and not UUID_RE.match(self.id_dispositivo):
            raise ValueError(
                "El Id. de dispositivo debe tener formato UUID "
                "(xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)."
            )

    def to_dict(self) -> dict:
        return {
            "id":             self.id,
            "id_equipo":      self.id_equipo,
            "id_serie":       self.id_serie,
            "id_dispositivo": self.id_dispositivo,
            "nombre":         self.nombre,
            "categoria":      self.categoria,
            "estado":         self.estado,
            "ubicacion":      self.ubicacion,
        }


@dataclass
class Movimiento:
    id:                  int
    tipo:                str
    elemento:            str
    id_equipo:           str
    fecha:               str
    responsable:         str
    ubicacion_origen:    str = ""
    ubicacion_destino:   str = ""
    obs:                 str = ""

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class Prestamo:
    id:               int
    elemento:         str
    id_equipo:        str
    id_serie:         str
    id_dispositivo:   str
    recibe:           str
    entrega:          str
    autoriza:         str
    fecha_entrega:    str
    fecha_devolucion: str
    estado:           str = "Pendiente"   # Pendiente | Devuelto
    obs:              str = ""
    fecha_real:       Optional[str] = None
    estado_devolucion: Optional[str] = None

    def validar(self) -> None:
        if self.fecha_devolucion < self.fecha_entrega:
            raise ValueError(
                "La fecha de devolución no puede ser anterior a la entrega."
            )

    def to_dict(self) -> dict:
        return self.__dict__.copy()
