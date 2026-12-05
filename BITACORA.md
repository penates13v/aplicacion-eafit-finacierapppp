# Bitácora

- Historia 1 (datos, QA defectos 1 y 6): models/datos.py. Arreglada la conexión (crear_tablas usa la conexión recibida y no la cierra; inicializar_basedatos abre y cierra). El importador lee utf-8-sig, importa solo gastos (negativos), los deja "por_clasificar" con categoría "imprevistos" y devuelve la cantidad.
- Historia 1 (backend, QA defectos 3, 5, 7, 14 y 1): app.py y models/reglas.py y requirements.txt. Creado models/reglas.py (validar_descripcion, validar_archivo_csv, calcular_resumen_mes, leer_valor). app.py: el CSV se guarda con tempfile y se borra en finally; validaciones y suma salen del controlador; texto "Asigne"; flash con categorías "success"/"error"; inicializar_basedatos() una vez al importar app. Creado requirements.txt (flask). Flask instalado con pip.

- Historia 1 (frontend, QA defectos 2, 4, 8, 10, 11, 12 y 13): templates/movimientos.html (flash con categorías, formulario de importación CSV con archivo_csv, label/id categoria, step 1, maxlength 200, ayuda de signo, sin error_descripcion), templates/index.html (rojo si gastos > 0), static/estilos.css (unidades px, .btn-primary completo, clases .success/.error de mensajes, .ayuda). PLAN T8, T9, T10 marcadas.

- Historia 2 (datos): models/datos.py. Agregada obtener_movimientos_del_mes(anio_mes) que devuelve solo movimientos 'clasificado' de un mes 'YYYY-MM' (SQL con parámetros). PLAN sin tareas de datos para la Historia 2; no se marcó nada.

- Historia 2 (backend): models/reglas.py y app.py. Agregadas calcular_semaforos_503020(movimientos), mes_actual() y constantes de grupos 50/30/20; la ruta / pasa semaforos, imprevistos, mensaje y totales del mes a index.html. PLAN: T6 marcada (firma distinta al texto, pendiente aprobar). T3 sigue abierta (falta colchón, Historia 3).

- Historia 2 (frontend): templates/index.html (bloque de tres semáforos con estado, porcentaje o "—", límite, barra con width inline y monto; mensaje arriba; imprevistos aparte) y static/estilos.css (agregado al final: clases .semaforo, estados verde/rojo/sin_datos, .barra, responsive a 600px). DISEÑO.md no existe: se usó el estilo de estilos.css existente. PLAN: notas en T8 y T10, sin cambiar casillas. Pendiente: probar en navegador.
- Historia 2 (backend, correcciones QA defectos 2 y 3): models/reglas.py. Las comparaciones de semáforo usan enteros con la cifra exacta (esenciales: monto*100 <= ingresos*50; disfrute: <= 30; ahorro: >= 20); el porcentaje mostrado sigue redondeado. "colchón" salió de CATEGORIAS_AHORRO (queda para la Historia 3). Pruebas de función directa: todos los casos de la decisión del coordinador dan lo esperado.

- Historia 2 (backend, cambio de porcentaje a 1 decimal): models/reglas.py. _porcentaje_redondeado ahora devuelve round(monto * 100 / ingresos, 1) (float); el estado sigue con la cifra exacta. Pruebas directas: 1.000.000 y 504.000 da 50.4 rojo; ahorro 199.999 da 20.0 rojo; ingresos 0 da sin_datos y None.

- Historia 2 (frontend, correcciones QA defectos 1, 5, 7 y porcentaje decimal): static/estilos.css guardado en UTF-8 (sin cambiar valores de color) y variables renombradas a --verde-semaforo y --rojo-semaforo; comentario de la sección de semáforos corregido. templates/index.html: 'Ultimos' cambiado a 'Últimos'; porcentaje se muestra tal cual con %. Pruebas de render: clases estado-verde/rojo/sin_datos presentes, variables CSS definidas.
FIN
- Demo Vercel (backend, sin base de datos): demo_vercel/app.py, demo_vercel/models/memoria.py (lista en memoria), demo_vercel/models/reglas.py (copia de models/reglas.py), demo_vercel/requirements.txt, demo_vercel/vercel.json, demo_vercel/README.md, y plantillas y estilos copiados a demo_vercel/templates y demo_vercel/static (solo cambio de pie en base.html). Pruebas con cliente de Flask: OK. No se despliega.
