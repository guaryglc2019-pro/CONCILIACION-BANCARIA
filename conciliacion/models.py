from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Iterable, List
import csv


@dataclass
class Movimiento:
    fecha: date
    descripcion: str
    referencia: str
    monto: Decimal
    origen: str

    @classmethod
    def desde_fila(
        cls,
        fila: dict[str, str],
        *,
        origen: str,
        formato_fecha: str = "%Y-%m-%d",
    ) -> "Movimiento":
        """Crea un movimiento desde un diccionario proveniente de csv.DictReader."""

        return cls(
            fecha=datetime.strptime(fila["fecha"], formato_fecha).date(),
            descripcion=fila.get("descripcion", "").strip(),
            referencia=fila.get("referencia", "").strip(),
            monto=Decimal(fila["monto"]),
            origen=origen,
        )


def cargar_movimientos(
    ruta_csv: str,
    *,
    origen: str,
    formato_fecha: str = "%Y-%m-%d",
) -> List[Movimiento]:
    """Lee un archivo CSV y retorna la lista de movimientos.

    El archivo debe tener las columnas: fecha, descripcion, referencia y monto.
    La columna monto se interpreta con Decimal para evitar errores de flotante.
    """

    movimientos: List[Movimiento] = []
    with open(ruta_csv, newline="", encoding="utf-8") as manejador:
        lector = csv.DictReader(manejador)
        campos = {campo.lower() for campo in lector.fieldnames or []}
        requeridos = {"fecha", "descripcion", "referencia", "monto"}
        if not requeridos.issubset(campos):
            faltantes = requeridos - campos
            raise ValueError(
                f"El archivo {ruta_csv} no contiene las columnas requeridas: {faltantes}"
            )

        for fila in lector:
            movimientos.append(
                Movimiento.desde_fila(
                    fila,
                    origen=origen,
                    formato_fecha=formato_fecha,
                )
            )
    return movimientos


def total_monto(movimientos: Iterable[Movimiento]) -> Decimal:
    return sum((mov.monto for mov in movimientos), start=Decimal("0"))
