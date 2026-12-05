# -*- coding: utf-8 -*-
"""app.py - Crea la aplicación Flask y registra los controladores (rutas).
    Se arranca con: python app.py
    Luego se abre http://localhost:5000 en el navegador.
"""

import os
import tempfile
from flask import Flask, render_template, request, redirect, url_for, flash
from models.datos import (
    guardar_movimiento,
    obtener_movimientos,
    obtener_movimientos_del_mes,
    importar_desde_csv,
    inicializar_basedatos,
)
from models.reglas import (
    leer_valor,
    validar_descripcion,
    validar_archivo_csv,
    mes_actual,
    calcular_semaforos_503020,
)


# Formato de pesos colombianos
def formato_pesos(valor):
    """Formatea un número entero como pesos colombianos con separadores de miles."""
    if valor is None:
        return "0"
    if isinstance(valor, str):
        try:
            valor = int(valor)
        except ValueError:
            return valor
    elif not isinstance(valor, (int, float)):
        return str(valor)
    return f"{valor:,.0f}".replace(",", ".")


# Crear la app Flask
app = Flask(__name__)
app.secret_key = "clave_secreta_para_sesiones"
app.jinja_env.filters["formato_pesos"] = formato_pesos

# Configuración
app.config["DATABASE"] = "datos.db"

# Crear datos.db y las tablas al arrancar (si no existen)
inicializar_basedatos()


# ---------- RUTAS DE LA HISTORIA 1 ----------

@app.route("/", methods=["GET"])
def index():
    """Página de inicio: resumen del mes con semáforos 50/30/20 (Historia 2).
    Los cálculos están en models/reglas.py; aquí solo se pide el mes y se pasa el resultado."""
    movimientos = obtener_movimientos()
    movimientos_del_mes = obtener_movimientos_del_mes(mes_actual())
    resumen = calcular_semaforos_503020(movimientos_del_mes)
    return render_template(
        "index.html",
        titulo="Resumen Mensual",
        movimientos=movimientos,
        ingresos=resumen["ingresos"],
        gastos=resumen["gastos_totales"],
        imprevistos=resumen["imprevistos"],
        semaforos=resumen["semaforos"],
        mensaje=resumen["mensaje"],
    )


@app.route("/movimientos", methods=["GET"])
def movimientos():
    """Página de formulario y lista de movimientos.
    Muestra los gastos importados por clasificar y todos los movimientos."""
    por_clasificar = obtener_movimientos(filtro_estado="por_clasificar")
    todos = obtener_movimientos()
    return render_template(
        "movimientos.html",
        titulo="Registrar Movimiento",
        movimientos_por_clasificar=por_clasificar,
        todos_los_movimientos=todos,
    )


@app.route("/movimientos", methods=["POST"])
def registrar_movimiento():
    """Recibe el formulario y guarda el movimiento.
    Historia 1.1: guarda el registro y muestra mensaje de éxito.
    Historia 1.2: si la descripción no es válida, muestra error y no guarda."""
    fecha = request.form.get("fecha", "")
    descripcion = request.form.get("descripcion", "").strip()
    valor = leer_valor(request.form.get("valor", "0"))
    categoria = request.form.get("categoria", "esenciales")

    error = validar_descripcion(descripcion, valor)
    if error:
        flash(error, "error")
        return redirect(url_for("movimientos"))

    guardar_movimiento(fecha, descripcion, valor, categoria, estado="clasificado")
    flash("Movimiento guardado correctamente", "success")
    return redirect(url_for("movimientos"))


@app.route("/importar-csv", methods=["POST"])
def importar_csv():
    """Importa gastos desde un CSV con separador punto y coma.
    Historia 1.3: importa los gastos y los deja con estado 'por clasificar'."""
    if "archivo_csv" not in request.files:
        flash("No se encontró el archivo.", "error")
        return redirect(url_for("movimientos"))

    archivo = request.files["archivo_csv"]
    error = validar_archivo_csv(archivo.filename)
    if error:
        flash(error, "error")
        return redirect(url_for("movimientos"))

    # Guardar el archivo en la carpeta temporal del sistema para leerlo con el modelo
    descriptor, ruta_temporal = tempfile.mkstemp(suffix=".csv")
    os.close(descriptor)
    try:
        archivo.save(ruta_temporal)
        importados = importar_desde_csv(ruta_temporal)
    finally:
        os.remove(ruta_temporal)

    if importados == 0:
        flash("El archivo no tiene gastos para importar.", "error")
    else:
        flash(
            f"Se importaron {importados} gastos por clasificar. Asigne la categoría a cada uno.",
            "success",
        )
    return redirect(url_for("movimientos"))


# ---------- ARRANQUE ----------

if __name__ == "__main__":
    # Se arranca con: python app.py y luego http://localhost:5000
    app.run(debug=True, port=5000)
