# -*- coding: utf-8 -*-
"""models/datos.py - Modelo de datos para la app de control financiero.
    Base de datos SQLite: crea datos.db automáticamente si no existe.
    Solo este archivo usa sqlite3. Las demás capas llaman a sus funciones.
"""

import csv
import os
import sqlite3

BASE_DATOS = "datos.db"

# Categoría que recibe un gasto importado mientras el usuario no le asigna una.
# Debe ser una de las categorías válidas de SPEC.md (sección 6).
CATEGORIA_POR_DEFECTO_IMPORTACION = "imprevistos"


def _obtener_conexion():
    """Abre una conexión nueva a datos.db y asegura que las tablas existan.
    El llamador es responsable de cerrar la conexión."""
    conn = sqlite3.connect(BASE_DATOS)
    conn.execute("PRAGMA journal_mode=WAL")
    crear_tablas(conn)
    return conn


def crear_tablas(conn):
    """Crea las tablas si no existen y llena config_sistema con los valores por defecto.
    Usa la conexión recibida; no la cierra."""
    cursor = conn.cursor()
    # Tabla de movimientos (ingresos y gastos)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE NOT NULL,
            descripcion TEXT NOT NULL,
            valor INTEGER NOT NULL,
            categoria TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'por_clasificar'
        )
    """)
    # Tabla de configuración del sistema (regla 50/30/20, moneda)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS config_sistema (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            regla_503020 TEXT NOT NULL DEFAULT '50/30/20',
            moneda TEXT NOT NULL DEFAULT 'COP'
        )
    """)
    # Insertar fila default en config_sistema si la tabla estaba vacía
    cursor.execute("SELECT COUNT(*) FROM config_sistema")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO config_sistema (id, regla_503020, moneda) VALUES (1, '50/30/20', 'COP')"
        )
    conn.commit()

def inicializar_basedatos():
    """Crea datos.db y las tablas si no existen. Se llama al arrancar la app."""
    conn = _obtener_conexion()
    conn.close()

# --- Funciones para movimientos ---

def guardar_movimiento(fecha, descripcion, valor, categoria, estado="por_clasificar"):
    """Guarda un nuevo movimiento en la base de datos."""
    conn = _obtener_conexion()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO movimientos (fecha, descripcion, valor, categoria, estado) VALUES (?, ?, ?, ?, ?)",
            (fecha, descripcion, valor, categoria, estado),
        )
        conn.commit()
    finally:
        conn.close()

def obtener_movimientos(filtro_categoria=None, filtro_estado=None):
    """Consulta movimientos, opcionalmente filtrados por categoría o estado."""
    conn = _obtener_conexion()
    try:
        cursor = conn.cursor()
        query = "SELECT id, fecha, descripcion, valor, categoria, estado FROM movimientos"
        condiciones = []
        parametros = []
        if filtro_categoria:
            condiciones.append("categoria = ?")
            parametros.append(filtro_categoria)
        if filtro_estado:
            condiciones.append("estado = ?")
            parametros.append(filtro_estado)
        if condiciones:
            query += " WHERE " + " AND ".join(condiciones)
        cursor.execute(query, parametros)
        return cursor.fetchall()
    finally:
        conn.close()

def obtener_movimientos_del_mes(anio_mes):
    """Devuelve los movimientos clasificados de un mes.
    anio_mes con formato 'YYYY-MM' (ej. '2026-12').
    Solo estado 'clasificado': los 'por_clasificar' no entran al semáforo.
    Devuelve tuplas (id, fecha, descripcion, valor, categoria, estado), ordenadas por fecha."""
    conn = _obtener_conexion()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, fecha, descripcion, valor, categoria, estado FROM movimientos "
            "WHERE substr(fecha, 1, 7) = ? AND estado = ? "
            "ORDER BY fecha, id",
            (anio_mes, "clasificado"),
        )
        return cursor.fetchall()
    finally:
        conn.close()

def actualizar_estado_movimiento(id_movimiento, nuevo_estado):
    """Actualiza el estado de un movimiento (ej. de 'por_clasificar' a 'clasificado')."""
    conn = _obtener_conexion()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE movimientos SET estado = ? WHERE id = ?",
            (nuevo_estado, id_movimiento),
        )
        conn.commit()
    finally:
        conn.close()

# --- Funciones para CSV import ---

def importar_desde_csv(ruta_archivo):
    """Importa solo gastos desde un CSV con separador punto y coma.
    Columnas: fecha;descripcion;valor;saldo (el saldo se ignora).
    - Solo se importan valores negativos (gastos). Se guardan con el signo del CSV (negativo).
    - Los ingresos (valor positivo o cero) se ignoran.
    - La fila de encabezado y las filas con valor no entero se ignoran.
    - Cada gasto queda con estado 'por_clasificar' y categoría 'imprevistos'
      hasta que el usuario le asigne una categoría.
    Devuelve la cantidad de gastos importados."""
    if not os.path.exists(ruta_archivo):
        return 0
    importados = 0
    conn = _obtener_conexion()
    try:
        cursor = conn.cursor()
        with open(ruta_archivo, "r", encoding="utf-8-sig", newline="") as f:
            lector = csv.reader(f, delimiter=";")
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
                cursor.execute(
                    "INSERT INTO movimientos (fecha, descripcion, valor, categoria, estado) VALUES (?, ?, ?, ?, ?)",
                    (fecha_str, descripcion, valor, CATEGORIA_POR_DEFECTO_IMPORTACION, "por_clasificar"),
                )
                importados += 1
        conn.commit()
    finally:
        conn.close()
    return importados
