from __future__ import annotations

import argparse
from decimal import Decimal

from .models import Movimiento, cargar_movimientos
from .reconciliacion import conciliar_movimientos


def crear_argumentos() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Conciliación de movimientos bancarios contra libro contable",
    )
    parser.add_argument("--banco", required=True, help="Ruta al CSV proveniente del banco")
    parser.add_argument(
        "--libro", required=True, help="Ruta al CSV con los registros del libro contable"
    )
    parser.add_argument(
        "--tolerancia",
        default="0",
        help="Diferencia máxima permitida entre montos (ej: 0.50)",
    )
    parser.add_argument(
        "--formato-fecha",
        default="%Y-%m-%d",
        help="Formato de fecha usado en los archivos (por defecto %%Y-%%m-%%d)",
    )
    return parser


def _imprimir_resumen(resultado) -> None:
    print("== Resumen de conciliación ==")
    print(f"Total banco : {resultado.total_banco}")
    print(f"Total libro : {resultado.total_libro}")
    print(f"Diferencia  : {resultado.diferencia}\n")

    print("Coincidencias:")
    for match in resultado.coincidencias:
        print(
            f" - {match.banco.fecha} {match.banco.descripcion} "
            f"(ref: {match.banco.referencia}) {match.banco.monto}"
        )

    print("\nPendientes en banco:")
    for mov in resultado.faltantes_banco:
        print(
            f" - {mov.fecha} {mov.descripcion} "
            f"(ref: {mov.referencia or 'N/A'}) {mov.monto}"
        )

    print("\nPendientes en libro:")
    for mov in resultado.faltantes_libro:
        print(
            f" - {mov.fecha} {mov.descripcion} "
            f"(ref: {mov.referencia or 'N/A'}) {mov.monto}"
        )


def main() -> None:
    parser = crear_argumentos()
    args = parser.parse_args()

    movimientos_banco = cargar_movimientos(
        args.banco, origen="banco", formato_fecha=args.formato_fecha
    )
    movimientos_libro = cargar_movimientos(
        args.libro, origen="libro", formato_fecha=args.formato_fecha
    )

    resultado = conciliar_movimientos(
        movimientos_banco,
        movimientos_libro,
        tolerancia=Decimal(str(args.tolerancia)),
    )
    _imprimir_resumen(resultado)


if __name__ == "__main__":
    main()
