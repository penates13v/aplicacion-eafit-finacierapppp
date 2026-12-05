# QA Historia 1 (segunda revisión)

Revisado por lectura del código y con pruebas ejecutadas en una copia temporal de la app (`%TEMP%\qa_h1_run`). No se tocaron archivos del proyecto ni su `datos.db`. Las pruebas usaron el cliente de Flask y un `python app.py` real en la copia. Los clics en el navegador no se hicieron: los pasos de cada criterio son para que los haga una persona.

## Criterios de la Historia 1

**1.1 (guardar registro y mensaje de éxito): CUMPLE**
- Evidencia:
  - Formulario: `templates/movimientos.html` L19-49.
  - Controlador: `app.py` L82-99. Lee datos, valida, guarda con estado "clasificado" (L97) y manda el flash de éxito (L98).
  - Modelo: `models/datos.py` L65-76 (INSERT y commit).
  - Mensaje: `movimientos.html` L6-14 pinta el flash con su categoría. `estilos.css` L59 le da color verde.
  - Prueba en la copia: un gasto válido y un ingreso válido muestran "Movimiento guardado correctamente" con clase `success`.
- Pasos en el navegador:
  1. Ejecutar `python app.py` en la carpeta del proyecto.
  2. Abrir http://localhost:5000/movimientos.
  3. Escribir fecha, descripción "Mercado", valor -50000 y categoría "Esenciales".
  4. Clic en "Guardar Movimiento". Debe salir un mensaje verde "Movimiento guardado correctamente".
  5. En "Todos los movimientos" debe aparecer "Mercado: -50.000 (esenciales)".

**1.2 (gasto sin descripción: error visible y no guardar): CUMPLE (con nota)**
- Evidencia:
  - El campo tiene `required` en `movimientos.html` L27. Con la descripción vacía, el navegador bloquea el envío y muestra su aviso.
  - La regla está en `models/reglas.py` L24-34 (`validar_descripcion`). Quita espacios y rechaza un gasto (valor < 0) sin texto.
  - `app.py` L92-95 manda el error como flash y redirige sin guardar.
  - `movimientos.html` L10 pinta el error con clase `error`; `estilos.css` L60 lo pone rojo y en negrita.
  - Prueba en la copia: descripción "   " con valor -50000 muestra "Escribe una descripción para el gasto." y no guarda.
- Nota: con descripción vacía el error que se ve es el aviso nativo del navegador, no el mensaje de la app. Un gasto solo se reconoce por el signo menos.
- Pasos en el navegador:
  1. En http://localhost:5000/movimientos, dejar la descripción vacía, valor -50000 y clic en "Guardar Movimiento". Debe salir el aviso del navegador y no guardar nada.
  2. Escribir la descripción "   " (solo espacios), valor -50000 y guardar. Debe salir en rojo "Escribe una descripción para el gasto.".
  3. La lista no debe cambiar.

**1.3 (importar CSV válido: gastos con estado "por clasificar"): CUMPLE (con reservas)**
- Evidencia:
  - Campo de archivo: `movimientos.html` L53-65.
  - Ruta: `app.py` L102-132. Guarda el archivo con `tempfile.mkstemp` (L116-118) y lo borra en `finally` (L122-123).
  - Modelo: `models/datos.py` L114-150. Lee en `utf-8-sig` (L129), salta los ingresos (L140-141), guarda con estado "por_clasificar" (L144) y categoría "imprevistos" (L15).
  - Prueba en la copia con `INSUMOS/extractos/extracto_banco_simulado_2026-12 (1).csv`: el archivo tiene 21 filas, 2 son ingresos. Se importaron 19 gastos, todos con estado "por_clasificar". Mensaje: "Se importaron 19 gastos por clasificar. Asigne la categoría a cada uno.".
- Reservas:
  - Un CSV en Windows ANSI (cp1252) da error 500 (defecto 1 abierto).
  - Los gastos importados quedan con categoría "imprevistos", y la app no tiene forma de cambiarla (defectos 2 y 6 abiertos).
- Pasos en el navegador:
  1. En http://localhost:5000/movimientos, bajar a "Importar extracto (.csv)".
  2. Clic en "Elegir archivo" y seleccionar `INSUMOS/extractos/extracto_banco_simulado_2026-12 (1).csv`.
  3. Clic en "Importar extracto (.csv)". Debe salir "Se importaron 19 gastos por clasificar...".
  4. En "Por clasificar (importados)" deben aparecer 19 gastos, y ningún ingreso (por ejemplo, "Pago de nomina" no debe aparecer).

## Sección 7 (en lo que toca a la Historia 1)

- **Arranque: CUMPLE** (ejecutado en la copia).
  - `python app.py` arrancó sin errores: "Running on http://127.0.0.1:5000".
  - GET / responde 200 y GET /movimientos responde 200.
  - Evidencia: `app.py` L48 y `models/datos.py` L18-24, L27-56, L58-61.
  - Paso en el navegador: ejecutar `python app.py` y abrir http://localhost:5000. Debe cargar sin errores en la consola.
- **Persistencia: CUMPLE** (ejecutado en la copia, sin navegador).
  - Primera ejecución: quedaron 22 registros en `datos.db`. Segunda ejecución, en un proceso nuevo: siguen los 22.
  - Paso en el navegador: guardar un movimiento (1.1), cerrar el servidor con Ctrl+C, ejecutar `python app.py` otra vez y abrir /movimientos. El registro debe seguir ahí.

## Reglas de AGENTS.md

- **Solo `models/datos.py` usa sqlite3: CUMPLE.**
- **Controladores (`app.py`) sin SQL: CUMPLE.**
- **Controladores sin cálculos del negocio: CUMPLE CON RESERVAS.** `app.py` L57-58 llama a `calcular_resumen_mes`. Quedan dos decisiones menores en el controlador: la categoría por defecto "esenciales" (L90) y el mensaje según `importados == 0` (L125).
- **Plantillas sin cálculos: CUMPLE CON RESERVAS.** Solo `templates/index.html` L16 (`'rojo' if gastos > 0`), que es una decisión de color, no una suma.
- **Validaciones y sumas en `models/reglas.py`: NO CUMPLE.** Las de descripción y resumen sí están en `reglas.py`. Pero la regla "solo gastos" (`datos.py` L140-141) y la categoría por defecto de importación (`datos.py` L15) están en la capa de datos.

## Defectos del QA anterior: estado

| # | Defecto | Estado | Evidencia |
|---|---|---|---|
| 1 | Arranque roto | CORREGIDO (probado) | `datos.py` L18-61; `app.py` L48 |
| 2 | Sin importador en la página | CORREGIDO | `movimientos.html` L53-65 |
| 3 | Ruta `/tmp/` | CORREGIDO | `app.py` L116-123 |
| 4 | Flash ilegible | CORREGIDO (probado) | `movimientos.html` L6-14; `estilos.css` L59-60 |
| 5 | Validación 1.2 en controlador | CORREGIDO | `reglas.py` L24-34; `app.py` L92 |
| 6 | Ingresos importados y categoría inválida | CORREGIDO (probado) | `datos.py` L140-141, L15, L144 |
| 7 | Suma del resumen en controlador | CORREGIDO | `app.py` L57-58; `reglas.py` L48-62 |
| 8 | `step="1000"` | CORREGIDO | `movimientos.html` L32 |
| 9 | Estructura incompleta | PARCIAL | Falta `controllers/` y `DISEÑO.md` |
| 10 | CSS con valores sin unidad | CORREGIDO | `estilos.css` L34, L37, L41, L46, L48, L50 |
| 11 | Marcado roto | CORREGIDO | `movimientos.html` L16, L37-38, L59 |
| 12 | Descripción sin límite de 200 | CORREGIDO (probado) | `movimientos.html` L27; `reglas.py` L32-33 |
| 13 | Signo como única forma de marcar gasto | ABIERTO (defecto 9) | `movimientos.html` L33 |
| 14 | "Ásignle" | CORREGIDO | `app.py` L129 |
| 15 | Ruta de base relativa | ABIERTO (defecto 8) | `datos.py` L11 |

## Defectos abiertos (del más grave al menos grave)

1. **CSV en ANSI da error 500.** `models/datos.py` L129 lee solo `utf-8-sig`. `app.py` L119-121 no captura el error. Probado: un CSV en cp1252 con "Cafetería" da 500. Alto.
2. **Categoría "imprevistos" por defecto a gastos importados sin aprobación.** `models/datos.py` L15 y L144. SPEC pide estado "por_clasificar", no esa categoría. Puede alterar el semáforo 50/30/20 más adelante. Requiere decisión del equipo. Medio-alto.
3. **Reglas del negocio en la capa de datos.** `models/datos.py` L140-141 (solo gastos) y L15. AGENTS dice que van en `models/reglas.py`. Medio.
4. **Estructura incumplida.** No existe la carpeta `controllers/`; las rutas están en `app.py` L53-132. Tampoco existe `DISEÑO.md`. Medio.
5. **Sin validación de fecha en el servidor.** `app.py` L87 toma la fecha sin revisarla. Probado: un POST directo con fecha vacía se guarda. Medio-bajo.
6. **Sin forma de asignar categoría a los importados.** `movimientos.html` L72-79 solo muestra la lista "por clasificar". Pregunta al equipo. Medio.
7. **Color decidido en la plantilla.** `templates/index.html` L16. Bajo.
8. **Ruta de la base relativa.** `models/datos.py` L11. Si se arranca desde otra carpeta, se crea otra base. Bajo.
9. **Sin campo ingreso/gasto.** El signo decide (`movimientos.html` L33). No está en SPEC: hay que preguntar antes de construirlo. Bajo.
10. **Ingreso con descripción de solo espacios se guarda sin descripción.** `models/reglas.py` L30. SPEC solo lo pide para gastos. Bajo.
11. **Formulario se vacía tras un error.** `app.py` L94-95. Bajo.

## Resumen

- Criterios de la Historia 1: **3 cumplen** (1.1, 1.2, 1.3), **0 no cumplen**, **0 no se pueden comprobar**. Las reservas de 1.2 y 1.3 están anotadas arriba.
- Sección 7: arranque **CUMPLE** y persistencia **CUMPLE**, ambos ejecutados en la copia. Falta confirmar en el navegador del proyecto real.
- Reglas de AGENTS: sqlite3 **CUMPLE**; controladores sin SQL **CUMPLE**; controladores sin cálculos **CUMPLE CON RESERVAS**; plantillas sin cálculos **CUMPLE CON RESERVAS**; validaciones y sumas en reglas **NO CUMPLE** (defecto 3).
- Defectos del QA anterior: 11 corregidos, 2 parciales (9 y 13), 1 abierto (15).
- Defectos abiertos: 11 (1 alto, 1 medio-alto, 4 medios, 5 bajos).

**Conclusión del tester:** la Historia 1 no puede darse por terminada todavía. Faltan resolver el error 500 con CSV en ANSI (defecto 1), la decisión sobre la categoría de los importados y cómo asignarla (defectos 2 y 6), y las reglas que quedaron en `datos.py` y la estructura (defectos 3 y 4).

---

# QA Historia 2 (revisión del tester)

Revisión por lectura del código y con prueba de la función `calcular_semaforos_503020` en memoria. No se hicieron clics en el navegador. Los pasos de cada criterio son para que una persona los haga.

## Criterios de la Historia 2

**2.1 (semáforo verde/rojo por cada categoría, comparando con 50/30/20): NO CUMPLE**
- Evidencia:
  - Lógica: `models/reglas.py` L107-160. Los tres grupos comparan el porcentaje con la regla. La base es el total de ingresos del mes (L121-130).
  - Presentación: `templates/index.html` L27-39 pinta los tres bloques. El color verde/rojo no se aplica (defecto 1).
  - Redondeo antes de comparar: `reglas.py` L80-82 y L97-102 (defecto 2).
- Pasos:
  1. Ejecutar `python app.py` y abrir http://localhost:5000/movimientos.
  2. Registrar un ingreso: fecha de hoy, descripción "Sueldo", valor 1000000, categoría Esenciales.
  3. Registrar un gasto: fecha de hoy, descripción "Arriendo", valor -300000, categoría Esenciales.
  4. Abrir http://localhost:5000/.
  5. Debe verse el bloque "Semáforo 50/30/20 del mes". Esenciales 30 % debe salir en verde. Hoy sale gris.

**2.2 (esenciales ≤ 50 % → verde): NO CUMPLE**
- Evidencia:
  - Lógica correcta: `reglas.py` L144 y L102.
  - Visual roto: `static/estilos.css` L69. La variable `var(--verde-sem\xe1foro)` usa la "á" en Latin-1, mientras que L3 la define en UTF-8. El verde no se aplica.
- Pasos: con ingreso 1000000 y gasto -500000 (Esenciales), Esenciales debe mostrar "50 %" en verde. Hoy sale gris.

**2.3 (esenciales > 50 % → rojo): NO CUMPLE**
- Evidencia:
  - El rojo tiene el mismo defecto de codificación (`estilos.css` L70 frente a L4).
  - La comparación falla cerca del 50 %: `reglas.py` L80-82 redondea antes de comparar. Con 504.000 sobre 1.000.000 (50,4 %) da "verde". Debe ser "rojo".
- Pasos: con ingreso 1000000 y gasto -504000 (Esenciales), Esenciales debe ser rojo. Hoy la lógica da verde y el color no se ve.

## Puntos verificados

- **Cálculo:** base = total de ingresos del mes (`reglas.py` L121-130). Porcentajes en enteros (L80-82). Redondeo previo a comparar (defecto 2).
- **Plantilla solo muestra:** `index.html` usa `s.estado` y `s.porcentaje` (L29, L31, L34). No compara ni suma porcentajes. La comparación `gastos > 0` en L16 ya venía de la Historia 1.
- **por_clasificar fuera del cálculo:** `reglas.py` L125-126 y `datos.py` L108-111. CUMPLE en código.
- **Sin ingresos:** `reglas.py` L89-96 (estado "sin_datos") y L167 (mensaje). `index.html` L23-25 y L31. CUMPLE en código.
- **Mes actual:** `reglas.py` L75-77 y `datos.py` L108. CUMPLE en código.
- **Imprevistos fuera de semáforos:** `reglas.py` L22 y L165. CUMPLE.
- **Solo gastos en cada categoría:** `reglas.py` L131-133. CUMPLE.
- **Ahorro e inversión:** agrupa ahorro, colchón, renta fija y renta variable, con mínimo 20 % (`reglas.py` L21, L158). SPEC solo dice "ahorro e inversión". Interpretación razonable, pero requiere confirmación (defecto 3).

## Reglas de AGENTS.md

- **Solo `models/datos.py` usa sqlite3:** CUMPLE.
- **`app.py` sin SQL ni cálculos:** CUMPLE (`app.py` L59-71 solo llama y pasa resultados).
- **Cálculos y comparaciones en `models/reglas.py`:** CUMPLE, excepto el redondeo previo (defecto 2).
- **Plantillas sin sumas ni comparación de porcentajes:** CUMPLE CON RESERVAS (`index.html` L16, ya marcado en Historia 1).
- **Historia 1 sin regresión en código:** no cambió la lógica de `/movimientos`. No se probó en navegador. Las líneas de QA de la Historia 1 ya no coinciden con `app.py` (se movieron 6 a 10 líneas).

## Resumen

- Criterios de la Historia 2: **0 cumplen**, **3 no cumplen** (2.1, 2.2, 2.3), **0 no se pueden comprobar** (el color se verificó en el código; falta confirmarlo en el navegador).

**Defectos abiertos, del más grave al menos grave:**

1. **Alto. Los colores verde y rojo no se aplican.** `static/estilos.css` L69-70 usan `--verde-sem\xe1foro` y `--rojo-sem\xe1foro` en Latin-1. L3-4 los definen en UTF-8. Todos los semáforos salen grises. Afecta 2.1, 2.2 y 2.3. Hay que pasar el archivo a UTF-8 y revisar que los nombres coincidan.
2. **Alto. Se compara el porcentaje redondeado.** `models/reglas.py` L80-82 y L97-102. Con 50,4 % en esenciales da verde (debe ser rojo). Hay que comparar con la cifra exacta (por ejemplo `monto * 100 <= ingresos * 50`) y redondear solo para mostrar.
3. **Medio. Colchón dentro de "Ahorro e inversión".** `reglas.py` L21. SPEC no dice qué entra. Requiere confirmación del experto y del equipo. Si no se aprueba, quitar "colchón" de la lista.
4. **Medio. DISEÑO.md no existe.** Ya estaba abierto en la Historia 1.
5. **Bajo. Estado "sin datos" en gris.** `reglas.py` L94 y `estilos.css` L71. SPEC pide solo verde o rojo. Hay que preguntar si se acepta un tercer estado.
6. **Bajo. Comparación de color en la plantilla.** `templates/index.html` L16 (`gastos > 0`). Ya estaba en la Historia 1.
7. **Bajo. Texto sin tilde.** `templates/index.html` L48: "Ultimos movimientos" debe ser "Últimos movimientos".
8. **Riesgo para la Historia 1 (ya abierto).** Los importados quedan como categoría "imprevistos" (`datos.py` L15, L144). Si luego se pueden clasificar sin cambiar la categoría, podrían sumar en "Imprevistos del mes".
9. **Bajo. Referencias de QA.md desactualizadas.** Las líneas de la Historia 1 ya no coinciden con `app.py`. Solo afecta la documentación.

**¿Se puede dar por terminada la Historia 2? No.** Hay que corregir el color (defecto 1) y el redondeo antes de comparar (defecto 2). Después, una persona repite los pasos de 2.1 a 2.3 en el navegador. El experto confirma la interpretación de "Ahorro e inversión" (defecto 3). El equipo aprueba el cambio de firma en PLAN.md T6.

---

# QA Historia 2 (revisión 2 del tester)

Revisión por lectura del código. No hubo clics en el navegador. Los pasos son para una persona.

## Criterios de la Historia 2

**2.1 (semáforo verde/rojo para esenciales, disfrute y ahorro e inversión): CUMPLE en código. El color final solo se confirma en el navegador.**
- Evidencia: `models/reglas.py` L141-164 (grupos), L87-107 (`_semaforo`), L124-133 (base de ingresos, solo "clasificado"). `templates/index.html` L27-39. `static/estilos.css` L3-4 y L69-70 (variables con el mismo nombre, UTF-8 válido).
- Pasos: 1) `python app.py`. 2) En /movimientos, ingreso 1000000 (Esenciales, fecha de hoy) y gasto -300000 (Esenciales). 3) En /, Esenciales "30.0 %" en verde; Disfrute "0.0 %" en verde; Ahorro e inversión "0.0 %" en rojo.

**2.2 (esenciales ≤ 50 % → verde): CUMPLE en código.**
- Evidencia: `reglas.py` L148 (`m * 100 <= i * 50`), L105. Con 500.000 sobre 1.000.000 da verde con "50.0 %".
- Pasos: ingreso 1000000 y gasto -500000 (Esenciales). Esenciales "50.0 %" en verde.

**2.3 (esenciales > 50 % → rojo): CUMPLE en código.**
- Evidencia: `reglas.py` L148 y L105. Con 504.000 sobre 1.000.000 da rojo. Muestra 50.4 (`reglas.py` L84; `index.html` L31).
- Pasos: ingreso 1000000 y gasto -504000 (Esenciales). Esenciales "50.4 %" en rojo.

## Decisiones del coordinador

- Cifra exacta y un decimal: CUMPLE (`reglas.py` L148, L155, L162; L84).
- "colchón" fuera de ahorro: CUMPLE (`reglas.py` L22).
- Sin ingresos: CUMPLE en código (`reglas.py` L89-99, L171; `index.html` L23-25, L31; `estilos.css` L68-71). El aviso y el gris se ven solo en el navegador.
- por_clasificar fuera: CUMPLE (`reglas.py` L128-129; `datos.py` L109).
- Imprevistos aparte: CUMPLE (`reglas.py` L23, L169; `index.html` L42-45).
- Mes actual: CUMPLE (`reglas.py` L76-78; `datos.py` L109).
- Plantilla solo muestra: CUMPLE CON RESERVAS. `index.html` L16 (`gastos > 0`) compara en la plantilla.

## Reglas de AGENTS.md

- Solo `models/datos.py` usa sqlite3: CUMPLE.
- `app.py` sin SQL: CUMPLE (ruta `/` L55-71).
- Cálculos en `models/reglas.py`: CUMPLE.
- Plantillas sin cálculos: CUMPLE CON RESERVAS (`index.html` L16).
- Estructura: NO CUMPLE. No existe `controllers/` ni `DISEÑO.md`.

## Regresiones de la Historia 1

- 1.1, 1.2 y 1.3: sin cambios que rompan la lógica.
- Abiertos de la Historia 1 (no son regresiones): CSV en cp1252 da error 500 (`datos.py` L147; `app.py` L125-129). Importados sin categoría real (`datos.py` L15, L162).

## Resumen

- Criterios de la Historia 2: **3 cumplen en código (2.1, 2.2, 2.3)**, 0 no cumplen, 0 no comprobables en código.
- Colores y aviso sin ingresos: solo se confirman en el navegador.

## Defectos abiertos (del más grave al menos grave)

1. **Medio.** Estructura incumplida: no existen `controllers/` ni `DISEÑO.md` (`app.py` L55-138).
2. **Medio.** Porcentaje de un decimal confunde cerca del límite: 50,04 % sale "50.0 %" en rojo (`reglas.py` L84; `index.html` L31). Decisión del coordinador por revisar.
3. **Medio.** La base de ingresos suma cualquier valor positivo (`reglas.py` L132-133). Un retiro positivo de CDT sube la base. Requiere decisión del experto.
4. **Medio-bajo.** Lógica en plantilla: `index.html` L16.
5. **Heredado (Historia 1).** CSV en ANSI da error 500 (`datos.py` L147; `app.py` L125-129).
6. **Heredado (Historia 1).** Importados sin categoría real (`datos.py` L15, L162).
7. **Bajo.** Gastos en "colchón" suman al total de gastos (`reglas.py` L135) pero no entran en ningún semáforo. Coherente con la decisión; conviene anotarlo.
8. **Bajo.** `datos.py` L109 depende del formato de fecha (`substr(fecha,1,7)`). Hoy no afecta.

## ¿Se puede dar por terminada la Historia 2?

**No todavía.** Faltan confirmar en el navegador:
1. Con -504000 de esenciales: rojo, "50.4 %".
2. Con -500000: verde, "50.0 %".
3. Sin ingresos del mes: aviso "Registra tus ingresos del mes para ver el semáforo." y tres bloques grises con "—".
4. Gasto de Imprevistos de -300000: aparece en su tarjeta y no cambia los semáforos.
5. Gasto con fecha del mes pasado: no aparece en el resumen.
6. Importar el CSV: el resumen no cambia.
7. Decisiones pendientes: presentación de un decimal, base de ingresos, y aprobación del cambio de firma en PLAN.md T6.
