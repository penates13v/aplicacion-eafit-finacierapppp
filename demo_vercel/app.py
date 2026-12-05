# -*- coding: utf-8 -*-
"""app.py - Demo de la app financiera para Vercel (sin base de datos).
    Los movimientos viven en memoria (models/memoria.py) y se borran al reiniciar.
    Vercel importa la variable 'app'. En local: python app.py y http://localhost:5000
"""

from flask import Flask, render_template, request, redirect, url_for, flash
from models.memoria import (
    guardar_movimiento,
    obtener_movimientos,
    obtener_movimientos_del_mes,
    importar_desde_texto,
    inicializar_memoria,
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
app.secret_key = "clave_demo_vercel"
app.jinja_env.filters["formato_pesos"] = formato_pesos

# Carga los 4 movimientos de ejemplo del mes actual (en memoria)
inicializar_memoria()


# ---------- RUTAS ----------

@app.route("/", methods=["GET"])
def index():
    """Resumen del mes con semáforos 50/30/20."""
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
    """Formulario y lista de movimientos."""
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
    """Recibe el formulario y guarda el movimiento (Historia 1.1 y 1.2)."""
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
    """Importa gastos desde un CSV con separador punto y coma (Historia 1.3).
    No escribe archivos: el contenido se lee en memoria."""
    if "archivo_csv" not in request.files:
        flash("No se encontró el archivo.", "error")
        return redirect(url_for("movimientos"))

    archivo = request.files["archivo_csv"]
    error = validar_archivo_csv(archivo.filename)
    if error:
        flash(error, "error")
        return redirect(url_for("movimientos"))

    texto = archivo.read().decode("utf-8-sig", errors="replace")
    importados = importar_desde_texto(texto)

    if importados == 0:
        flash("El archivo no tiene gastos para importar.", "error")
    else:
        flash(
            f"Se importaron {importados} gastos por clasificar. Asigne la categoría a cada uno.",
            "success",
        )
    return redirect(url_for("movimientos"))


# ---------- ARRANQUE LOCAL ----------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
