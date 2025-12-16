from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, List, Tuple

from .models import Movimiento, total_monto


@dataclass
class Coincidencia:
    banco: Movimiento
    libro: Movimiento


@dataclass
class ResultadoConciliacion:
    coincidencias: List[Coincidencia]
    faltantes_banco: List[Movimiento]
    faltantes_libro: List[Movimiento]

    @property
    def total_banco(self) -> Decimal:
        montos_banco = (c.banco for c in self.coincidencias)
        return total_monto(montos_banco) + total_monto(self.faltantes_banco)

    @property
    def total_libro(self) -> Decimal:
        montos_libro = (c.libro for c in self.coincidencias)
        return total_monto(montos_libro) + total_monto(self.faltantes_libro)

    @property
    def diferencia(self) -> Decimal:
        return self.total_banco - self.total_libro


class MotorConciliacion:
    def __init__(self, tolerancia: Decimal = Decimal("0")) -> None:
        self.tolerancia = tolerancia

    def conciliar(
        self,
        movimientos_banco: Iterable[Movimiento],
        movimientos_libro: Iterable[Movimiento],
    ) -> ResultadoConciliacion:
        banco_restante = list(movimientos_banco)
        libro_restante = list(movimientos_libro)
        coincidencias: List[Coincidencia] = []

        for mov_banco in list(banco_restante):
            indice = self._encontrar_coincidencia(mov_banco, libro_restante)
            if indice is None:
                continue
            mov_libro = libro_restante.pop(indice)
            banco_restante.remove(mov_banco)
            coincidencias.append(Coincidencia(banco=mov_banco, libro=mov_libro))

        return ResultadoConciliacion(
            coincidencias=coincidencias,
            faltantes_banco=banco_restante,
            faltantes_libro=libro_restante,
        )

    def _encontrar_coincidencia(
        self, mov_banco: Movimiento, movimientos_libro: List[Movimiento]
    ) -> int | None:
        for indice, mov_libro in enumerate(movimientos_libro):
            if self._coinciden(mov_banco, mov_libro):
                return indice
        return None

    def _coinciden(self, mov_banco: Movimiento, mov_libro: Movimiento) -> bool:
        if mov_banco.referencia and mov_libro.referencia:
            misma_referencia = mov_banco.referencia == mov_libro.referencia
        else:
            misma_referencia = False

        diferencia_monto = abs(mov_banco.monto - mov_libro.monto)
        monto_igual = diferencia_monto <= self.tolerancia

        return misma_referencia and monto_igual


def conciliar_movimientos(
    movimientos_banco: Iterable[Movimiento],
    movimientos_libro: Iterable[Movimiento],
    *,
    tolerancia: Decimal = Decimal("0"),
) -> ResultadoConciliacion:
    motor = MotorConciliacion(tolerancia=tolerancia)
    return motor.conciliar(movimientos_banco, movimientos_libro)
