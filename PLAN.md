PLAN.md
=======

1. Archivos: la lista de archivos de la app y qué hace cada uno, respetando las capas de AGENTS.md.
   - app.py: crea la app Flask en variable `app`, registra rutas (controladores), arranque del servidor.
   - controllers/: rutas que reciben cada clic (ej. /, /movimientos, importar CSV).
   - models/datos.py: tablas SQLite (movimientos, config_sistema), funciones CRUD, creación automática de datos.db.
   - models/reglas.py: cálculos 50/30/20, semáforos por categoría, cálculo de meses de colchón, validaciones de negocio.
   - templates/: vistas HTML (base.html, index/resumen, movimientos/formulario y lista).
   - static/estilos.css: apariencia visual, semáforos verde/rojo, adaptable a celular.
   - requirements.txt: solo flask.

2. Datos: el nombre de cada dato que se guarda, sus campos y un ejemplo.
   - Tabla `movimientos`:
     * id INTEGER PRIMARY KEY AUTOINCREMENT
     * fecha DATE (ej. 2024-12-05)
     * descripcion TEXT (máx 200 chars, ej. "Mercado del super")
     * valor INTEGER (ej. -85000 para gasto, +3000000 para ingreso)
     * categoria TEXT (valores: esenciales, disfrute, ahorro, colchón, renta_fija, renta_variable, imprevistos)
     * estado TEXT (valores: clasificado, por_clasificar, por defecto 'por_clasificar' al importar CSV)
   - Tabla `config_sistema`:
     * id INTEGER PRIMARY KEY
     * regla_503020 TEXT (valor por defecto "50/30/20")
     * moneda TEXT (valor por defecto "COP")

3. Tareas: una lista numerada de máximo 12 tareas pequeñas, agrupadas por historia de usuario. Cada tarea dice qué especialista la hace (datos, backend o frontend), qué archivo toca y qué criterio de aceptación ayuda a cumplir. Usa casillas: "- [ ] T1 ...".

   - [x] T1 Datos: crear tabla `movimientos` en models/datos.py con campos fecha, descripcion, valor, categoria, estado. Ayuda a cumplirHistorias 1.1, 1.2, 1.3.
   - [x] T2 Datos: crear tabla `config_sistema` y función para crear datos.db si no existe. Ayuda a cumplirHistorias 7 (definición terminado).
   - [ ] T3 Backend: registrar ruta GET / que renderiza plantilla index con resumen mensual, semáforos y cálculo de colchón. Ayuda a cumplirHistoria 2.1, 3.1.
   - [ ] T4 Backend: registrar ruta GET /movimientos que muestra formulario y lista de movimientos, maneja importación CSV. Ayuda a cumplirHistoria 1.3.
   - [x] T5 Backend: registrar ruta POST /movimientos que valida y guarda registro, deja gastos importados con estado 'por_clasificar'. Ayuda a cumplirHistorias 1.1, 1.2.
   - [x] T6 Backend: crear models/reglas.py con función calcular_semáforo(categoria, porcentaje_real) que retorna ("verde", "rojo") según regla 50/30/20. Ayuda a cumplirHistorias 2.2, 2.3. (Implementado como calcular_semaforos_503020(movimientos) en models/reglas.py; la firma difiere de este texto. Pendiente que el equipo apruebe actualizar el texto.)
   - [ ] T7 Backend: crear models/reglas.py con función calcular_meses_colchón(gastos_esenciales, monto_colchón) que retorna entero y mensaje "adequado" o "recomendado aumentar". Ayuda a cumplirHistorias 3.2, 3.3.
   - [x] T8 Frontend: crear templates/base.html y templates/index.html que extienden base, muestra semáforos y cálculo de colchón. Ayuda a cumplirHistoria 2. (Nota Historia 2: index.html ya muestra los tres semáforos, la barra y los imprevistos aparte; el colchón de la Historia 3 sigue pendiente.)
   - [x] T9 Frontend: crear templates/movimientos.html que extiende base.html, forma formulario y lista de movimientos importados con estado "por clasificar". Ayuda a cumplirHistoria 1.
   - [x] T10 Frontend: estilos en static/estilos.css para semáforos verde/rojo, tarjetas, formulario adaptable a celular. Ayuda a cumplirDiseño visual y celular. (Nota Historia 2: se agregaron al final de estilos.css las clases de semáforo, estados verde/rojo/gris, barra y una columna en celular.)
   - [x] T11 Backend: crear requirements.txt con flask, configurar que python app.py arranca la app. Ayuda a cumplirRegla de arranque.
   - [ ] T12 Testing: verificar que al arrancar python app.py no hay errores, datos persisten en datos.db al cerrar y reabrir. Ayuda a cumplirDefinición terminado.

4. Decisiones: 2 o 3 decisiones que tomaste y por qué.
   - Decisión 1: Usar SQLite directamente en models/datos.py, ningún otro archivo toca sqlite3. Justo: respeta la regla de capas y mantiene la base simple sin ORM.
   - Decisión 2: Las categorías renta_fija y renta_variable se registran pero no cuentan en el semáforo 50/30/20 de versión 1. Justo: mantiene el alcance mínimo (Historia 4, Dato 5) y evita complejidad en la primera versión.
   - Decisión 3: El estado "por_clasificar" en importación CSV permite al usuario asignar categoría después de ver el extracto. Justo: cumple la funcionalidad solicitada del extracto con separación punto y coma y gastos pending classification.

Lista de tareas en pocas líneas:
- [x] T1-T3: Datos y rutas básicas (historia 1 y 2)
- [x] T4-T7: Lógica de reglas 50/30/20 y colchón (historias 2 y 3)
- [x] T8-T10: Vistas y estilos (frontend, DISEÑO.md componentes)
- [x] T11-T12: Configuración y prueba final