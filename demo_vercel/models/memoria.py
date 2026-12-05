# -*- coding: utf-8 -*-
"""models/memoria.py - Almacén en memoria para la demo de Vercel.
    Imita las funciones de models/datos.py de la app principal, pero guarda los
    movimientos en una lista de Python. No usa base de datos ni archivos.
    ATENCIÓN: los datos se borran al reiniciar el servidor o al dormirse la función.
    Cada movimiento es una tupla (id, fecha, descripcion, valor, categoria, estado).
"""

import csv
import datetime
import io

# Categoría que recibe un gasto importado mientras el usuario no le asigna una.
CATEGORIA_POR_DEFECTO_IMPORTACION = "imprevistos"

_movimientos = []
_siguiente_id = 1


def _agregar(fecha, descripcion, valor, categoria, estado):
    global _siguiente_id
    movimiento = (_siguiente_id, fecha, descripcion, valor, categoria, estado)
    _movimientos.append(movimiento)
    _siguiente_id += 1
    return movimiento


# --- Funciones para movimientos (mismas firmas que models/datos.py) ---

def guardar_movimiento(fecha, descripcion, valor, categoria, estado="por_clasificar"):
    """Guarda un nuevo movimiento en la lista en memoria."""
    _agregar(fecha, descripcion, valor, categoria, estado)


def obtener_movimientos(filtro_categoria=None, filtro_estado=None):
    """Consulta movimientos, opcionalmente filtrados por categoría o estado."""
    resultado = list(_movimientos)
    if filtro_categoria:
        resultado = [m for m in resultado if m[4] == filtro_categoria]
    if filtro_estado:
        resultado = [m for m in resultado if m[5] == filtro_estado]
    return resultado


def obtener_movimientos_del_mes(anio_mes):
    """Devuelve los movimientos clasificados de un mes ('YYYY-MM'), ordenados por fecha.
    Solo estado 'clasificado': los 'por_clasificar' no entran al semáforo."""
    movimientos = [
        m for m in _movimientos
        if str(m[1])[:7] == anio_mes and m[5] == "clasificado"
    ]
    return sorted(movimientos, key=lambda m: (str(m[1]), m[0]))


def actualizar_estado_movimiento(id_movimiento, nuevo_estado):
    """Cambia el estado de un movimiento (ej. de 'por_clasificar' a 'clasificado')."""
    for i, m in enumerate(_movimientos):
        if m[0] == id_movimiento:
            _movimientos[i] = (m[0], m[1], m[2], m[3], m[4], nuevo_estado)
            return


# --- Funciones para CSV import ---

def importar_desde_texto(texto):
    """Importa solo gastos desde el contenido de un CSV con separador punto y coma.
    Columnas: fecha;descripcion;valor;saldo (el saldo se ignora).
    - Solo se importan valores negativos (gastos). Se guardan con el signo del CSV.
    - Los ingresos (valor positivo o cero) se ignoran.
    - La fila de encabezado y las filas con valor no entero se ignoran.
    - Cada gasto queda con estado 'por_clasificar' y categoría 'imprevistos'.
    Devuelve la cantidad de gastos importados."""
    importados = 0
    lector = csv.reader(io.StringIO(texto), delimiter=";")
    for fila in lector:
        if len(fila) < 3:
            continue
        fecha_str = fila[0].strip()
        descripcion = fila[1].strip()
        try:
            valor = int(fila[2].strip())
        except ValueError:
            continue  # encabezado u otra fila no numérica
        if valor >= 0:
            continue  # ingreso: no se importa
        _agregar(fecha_str, descripcion, valor, CATEGORIA_POR_DEFECTO_IMPORTACION, "por_clasificar")
        importados += 1
    return importados


# --- Datos de ejemplo ---

def inicializar_memoria():
    """Carga 4 movimientos de ejemplo del mes actual si la lista está vacía.
    Son datos de muestra para que la demo se vea funcional."""
    if _movimientos:
        return
    primero = datetime.date.today().replace(day=1)
    dia = lambda n: primero.replace(day=n).isoformat()
    guardar_movimiento(dia(1), "Sueldo", 3000000, "esenciales", estado="clasificado")
    guardar_movimiento(dia(2), "Arriendo", -1200000, "esenciales", estado="clasificado")
    guardar_movimiento(dia(3), "Salidas", -300000, "disfrute", estado="clasificado")
    guardar_movimiento(dia(4), "CDT", -200000, "renta_fija", estado="clasificado")
