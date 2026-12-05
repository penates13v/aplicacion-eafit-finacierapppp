# -*- coding: utf-8 -*-
"""models/reglas.py - Reglas y cálculos del negocio.
    Los controladores llaman a estas funciones; no calculan ni validan por su cuenta.
    No usa sqlite3: los datos llegan como listas de movimientos desde models/datos.py.
"""

import datetime

LARGO_MAXIMO_DESCRIPCION = 200

MENSAJE_SIN_DESCRIPCION = "Escribe una descripción para el gasto."
MENSAJE_DESCRIPCION_LARGA = "La descripción no puede tener más de 200 caracteres."
MENSAJE_SIN_ARCHIVO = "Nombre de archivo vacío."
MENSAJE_NO_ES_CSV = "El archivo debe tener extensión .csv."
MENSAJE_SIN_INGRESOS = "Registra tus ingresos del mes para ver el semáforo."

# Grupos de la regla 50/30/20 (SPEC historia 2, NEGOCIO.md sección 3).
# "imprevistos" no entra en ningún semáforo: solo se suma aparte.
CATEGORIAS_ESENCIALES = ["esenciales"]
CATEGORIAS_DISFRUTE = ["disfrute"]
# El colchón no entra en "Ahorro e inversión": se mide en la Historia 3.
CATEGORIAS_AHORRO = ["ahorro", "renta_fija", "renta_variable"]
CATEGORIA_IMPREVISTOS = "imprevistos"


def leer_valor(texto):
    """Convierte el valor escrito en el formulario a pesos enteros.
    Si el texto no es un número entero, devuelve 0."""
    try:
        return int((texto or "").strip())
    except ValueError:
        return 0


def validar_descripcion(descripcion, valor):
    """Valida la descripción de un movimiento (SPEC 1.2 y sección 6).
    - Un gasto (valor negativo) necesita descripción. Los espacios no cuentan.
    - Ningún movimiento puede tener más de 200 caracteres.
    Devuelve el mensaje de error, o None si la descripción es válida."""
    texto = (descripcion or "").strip()
    if valor < 0 and not texto:
        return MENSAJE_SIN_DESCRIPCION
    if len(texto) > LARGO_MAXIMO_DESCRIPCION:
        return MENSAJE_DESCRIPCION_LARGA
    return None


def validar_archivo_csv(nombre_archivo):
    """Revisa que el nombre del archivo subido sea un CSV.
    Devuelve el mensaje de error, o None si el nombre es válido."""
    nombre = (nombre_archivo or "").strip()
    if nombre == "":
        return MENSAJE_SIN_ARCHIVO
    if not nombre.lower().endswith(".csv"):
        return MENSAJE_NO_ES_CSV
    return None


def calcular_resumen_mes(movimientos):
    """Suma ingresos y gastos de una lista de movimientos.
    Cada movimiento es una tupla (id, fecha, descripcion, valor, categoria, estado).
    Devuelve un diccionario con pesos enteros:
      - ingresos: suma de los valores positivos.
      - gastos: suma de los valores negativos, en positivo (es el total gastado)."""
    ingresos = 0
    gastos = 0
    for movimiento in movimientos:
        valor = int(movimiento[3])
        if valor > 0:
            ingresos += valor
        elif valor < 0:
            gastos += -valor
    return {"ingresos": ingresos, "gastos": gastos}


def mes_actual():
    """Devuelve el mes del calendario actual en formato 'YYYY-MM'."""
    return datetime.date.today().strftime("%Y-%m")


def _porcentaje_redondeado(monto, ingresos):
    """Porcentaje de monto sobre ingresos, redondeado a 1 decimal (solo para mostrar).
    El estado del semáforo no usa este valor: se calcula con la cifra exacta."""
    return round(monto * 100 / ingresos, 1)


def _semaforo(nombre, limite, monto, ingresos, cumple):
    """Arma el semáforo de un grupo.
    cumple(monto, ingresos) dice si el grupo respeta la regla, con la cifra exacta
    (sin redondear). El porcentaje mostrado sí se redondea, solo para mostrar.
    Sin ingresos no hay porcentaje: el estado queda en 'sin_datos'."""
    if ingresos == 0:
        return {
            "nombre": nombre,
            "porcentaje": None,
            "limite": limite,
            "estado": "sin_datos",
            "monto": monto,
        }
    porcentaje = _porcentaje_redondeado(monto, ingresos)
    return {
        "nombre": nombre,
        "porcentaje": porcentaje,
        "limite": limite,
        "estado": "verde" if cumple(monto, ingresos) else "rojo",
        "monto": monto,
    }


def calcular_semaforos_503020(movimientos):
    """Calcula los semáforos de la regla 50/30/20 de un mes (SPEC historia 2).
    movimientos: lista de tuplas (id, fecha, descripcion, valor, categoria, estado),
    ya filtrada por mes (models/datos.py). Aquí también se ignoran los 'por_clasificar'.
    Base del porcentaje: el total de ingresos del mes (suma de valores positivos).
    Cada categoría suma el valor absoluto de sus gastos (valores negativos).
    Devuelve un diccionario:
      - ingresos (int): suma de valores positivos.
      - gastos_totales (int): suma de valores negativos, en positivo.
      - imprevistos (int): suma en pesos de los gastos de la categoría imprevistos.
      - semaforos: lista de tres diccionarios, en este orden: Esenciales, Disfrute,
        Ahorro e inversión. Cada uno trae nombre, porcentaje (float con 1 decimal, o None si no hay
        ingresos), limite (texto), estado ('verde', 'rojo' o 'sin_datos') y monto (int).
      - mensaje: texto para mostrar si no hay ingresos, o None."""
    ingresos = 0
    gastos_totales = 0
    montos = {}
    for movimiento in movimientos:
        if movimiento[5] != "clasificado":
            continue  # 'por_clasificar' no entra a ningún semáforo
        valor = int(movimiento[3])
        categoria = movimiento[4]
        if valor > 0:
            ingresos += valor  # ingreso: es la base del porcentaje, no un gasto de grupo
        elif valor < 0:
            gastos_totales += -valor
            montos[categoria] = montos.get(categoria, 0) + -valor

    def suma(categorias):
        return sum(montos.get(c, 0) for c in categorias)

    semaforos = [
        _semaforo(
            "Esenciales",
            "hasta 50 %",
            suma(CATEGORIAS_ESENCIALES),
            ingresos,
            # monto/ingresos <= 50 %, en enteros: monto * 100 <= ingresos * 50
            lambda m, i: m * 100 <= i * 50,
        ),
        _semaforo(
            "Disfrute",
            "hasta 30 %",
            suma(CATEGORIAS_DISFRUTE),
            ingresos,
            lambda m, i: m * 100 <= i * 30,
        ),
        _semaforo(
            "Ahorro e inversión",
            "al menos 20 %",
            suma(CATEGORIAS_AHORRO),
            ingresos,
            lambda m, i: m * 100 >= i * 20,
        ),
    ]

    return {
        "ingresos": ingresos,
        "gastos_totales": gastos_totales,
        "imprevistos": montos.get(CATEGORIA_IMPREVISTOS, 0),
        "semaforos": semaforos,
        "mensaje": MENSAJE_SIN_INGRESOS if ingresos == 0 else None,
    }
