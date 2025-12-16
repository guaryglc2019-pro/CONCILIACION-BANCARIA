# CONCILIACION-BANCARIA

Pequeña utilidad en Python para conciliar movimientos bancarios contra un libro contable usando archivos CSV.

## Requisitos

- Python 3.10 o superior.

## Uso rápido

Ejemplo con los archivos de muestra incluidos:

```bash
python -m conciliacion --banco samples/banco.csv --libro samples/libro.csv
```

Opcionalmente se puede indicar una tolerancia en montos y un formato de fecha personalizado:

```bash
python -m conciliacion \
  --banco mis_datos/banco.csv \
  --libro mis_datos/libro.csv \
  --tolerancia 0.50 \
  --formato-fecha %d/%m/%Y
```

Los archivos CSV deben tener las columnas: `fecha`, `descripcion`, `referencia` y `monto`.

## Estructura del proyecto

- `conciliacion/`: paquete con la lógica de conciliación y la interfaz de línea de comandos.
- `samples/`: datos de ejemplo para pruebas rápidas.
- `tests/`: pruebas unitarias con `pytest`.

## Ejecutar pruebas

```bash
python -m pytest
```
