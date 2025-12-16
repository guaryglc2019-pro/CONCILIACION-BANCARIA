from decimal import Decimal
from datetime import date

from conciliacion.models import Movimiento
from conciliacion.reconciliacion import MotorConciliacion, conciliar_movimientos


def crear_movimiento(fecha: str, descripcion: str, referencia: str, monto: str, origen: str):
    return Movimiento(
        fecha=date.fromisoformat(fecha),
        descripcion=descripcion,
        referencia=referencia,
        monto=Decimal(monto),
        origen=origen,
    )


def test_conciliacion_basica():
    banco = [
        crear_movimiento("2024-05-01", "Deposito", "REF1", "100", "banco"),
        crear_movimiento("2024-05-02", "Pago", "REF2", "-50", "banco"),
    ]
    libro = [
        crear_movimiento("2024-05-01", "Venta", "REF1", "100", "libro"),
        crear_movimiento("2024-05-03", "Gasto", "REF3", "-20", "libro"),
    ]

    resultado = conciliar_movimientos(banco, libro)

    assert len(resultado.coincidencias) == 1
    assert resultado.coincidencias[0].banco.referencia == "REF1"
    assert len(resultado.faltantes_banco) == 1
    assert len(resultado.faltantes_libro) == 1
    assert resultado.diferencia == Decimal("-30")


def test_tolerancia_en_monto():
    banco = [crear_movimiento("2024-05-01", "Deposito", "REF1", "100.00", "banco")]
    libro = [crear_movimiento("2024-05-01", "Venta", "REF1", "99.98", "libro")]

    motor = MotorConciliacion(tolerancia=Decimal("0.05"))
    resultado = motor.conciliar(banco, libro)

    assert len(resultado.coincidencias) == 1
    assert resultado.diferencia == Decimal("0.02")


def test_sin_referencia_no_concilia():
    banco = [crear_movimiento("2024-05-01", "Deposito", "", "100.00", "banco")]
    libro = [crear_movimiento("2024-05-01", "Venta", "", "100.00", "libro")]

    resultado = conciliar_movimientos(banco, libro)

    assert not resultado.coincidencias
    assert len(resultado.faltantes_banco) == 1
    assert len(resultado.faltantes_libro) == 1
