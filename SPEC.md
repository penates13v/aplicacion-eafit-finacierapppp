SPEC.md
=======

1. Problema
   Una persona que vive de su sueldo en Colombia no sabe en qué se le va la plata ni si está ahorrando lo suficiente. Lleva el control en la cabeza o en notas del celular, lo que genera ansiedad y desorganización financiera al final del mes. No tiene una forma visual de ver si respeta la regla 50/30/20 ni cuánto tiempo podría sobrevivir si pierde su empleo.

2. Usuarios
   - Usuario principal: persona que vive de su sueldo en Colombia, usa la app desde una computadora (desktop/laptop).
   - Dispositivo: computador de escritorio o laptop, navegador web.
   - No hay otros usuarios: es una app personal, sin registros, sin contraseñas.

3. Historias de usuario
   1. Como persona que vive de su sueldo quiero registrar mis ingresos y gastos con fecha, descripción, valor y categoría para tener un registro organizado de mi dinero.
   2. Como persona que quiere cuidar su dinero quiero ver un resumen mensual con un semáforo verde o rojo por categoría para saber si estoy dentro de la regla 50/30/20.
   3. Como persona que quiere seguridad financiera quiero saber cuántos meses de gastos esenciales cubre mi colchón o fondo de emergencia.

4. Criterios de aceptación
   Historia 1: Registrar ingresos y gastos
   1.1. CUANDO el usuario llena el formulario con fecha, descripción, valor y categoría Y hace clic en "Guardar" ENTONCES el sistema debe guardar el registro y mostrar un mensaje de éxito.
   1.2. SI el usuario intenta registrar un gasto sin descripción ENTONCES el sistema debe mostrar un error visible y no guardar el registro.
   1.3. SI el usuario importa un archivo CSV válido ENTONCES el sistema debe importar los gastos y dejarlos con estado "por clasificar" para asignar categoría.

   Historia 2: Ver semáforo 50/30/20
   2.1. CUANDO el usuario entra a la página de resumen mensual ENTONCES el sistema debe mostrar un semáforo (verde/rojo) para cada categoría (esenciales, disfrute, ahorro e inversión) comparando el porcentaje real vs. la regla 50/30/20.
   2.2. SI el porcentaje de esenciales es <= 50 % ENTONCES el semáforo de esenciales debe verse verde.
   2.3. SI el porcentaje de esenciales es > 50 % ENTONCES el semáforo de esenciales debe verse rojo.

   Historia 3: Calcular colchón de emergencia
   3.1. CUANDO el usuario ve el resumen mensual ENTONCES el sistema debe calcular y mostrar cuántos meses de gastos esenciales cubre el saldo del colchón/fondo de emergencia.
   3.2. SI el colchón es >= 3 meses de gastos esenciales ENTONCES el sistema debe mostrar un mensaje de "fondo adequate".
   3.3. SI el colchón es < 3 meses de gastos esenciales ENTONCES el sistema debe mostrar un mensaje de "recomendado aumentar colchón".

5. Alcance: Versión 1
   - Entrada: registro manual de ingresos/gastos, importación de CSV con separador punto y coma.
   - Categorías: esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos.
   - Salidas: resumen mensual, semáforos por categoría, cálculo de meses de colchón.
   - No entra: usuarios y contraseñas, pagos reales, integración bancaria, múltiples dispositivos, IA, recomendaciones de inversión.

6. Datos
   - Tabla: movimientos
     * id (entero, primary key)
     * fecha (fecha, ej. 2024-12-05)
     * descripcion (texto, máximo 200 caracteres)
     * valor (entero, pesos colombianos, positivo para ingresos, negativo para gastos)
     * categoria (texto, valores: 'esenciales', 'disfrute', 'ahorro', 'colchón', 'renta_fija', 'renta_variable', 'imprevistos')
     * estado (texto, valores: 'clasificado', 'por_clasificar', por defecto 'por_clasificar' al importar CSV)
   - Tabla: config_sistema
     * regla_503020 (texto, valor por defecto "50/30/20")
     * moneda (texto, valor por defecto "COP")

7. Definición de terminado
   - Todos los criterios de aceptación cumplen (se pueden comprobar haciendo clic en el navegador).
   - Los datos registrados se guardan en la base de datos SQLite y persisten al cerrar y volver a abrir la app.
   - No hay errores al arrancar la app con: python app.py.
   - El semáforo y el cálculo de colchón muestran valores correctos según las fórmulas del NEGOCIO.md.

8. Preguntas abiertas
   1. ¿El CSV de importación debe soportar encabezados opcionales o siempre primeros renglones son datos?
   2. ¿Se requiere validar que el saldo inicial del extracto sea consistente con los registros existentes?
   3. ¿Cómo manejar los meses que no tienen movimientos importados? ¿Mostrar cero o omitir?
   4. ¿Las categorías 'renta_fija' y 'renta_variable' son solo para registro o también afectan el semáforo 50/30/20?
   5. ¿Se quiere alguna alerta cuando el colchón cae por debajo de 2 meses?

Resumen: La app web ayudará a una persona de sueldo colombiano a controlar ingresos/gastos, ver si respeta la regla 50/30/20 con semáforos y calcular su fondo de emergencia.

Preguntas abiertas:
1. ¿El CSV de importación debe soportar encabezados opcionales o siempre primeros renglones son datos?
2. ¿Se requiere validar que el saldo inicial del extracto sea consistente con los registros existentes?
3. ¿Cómo manejar los meses que no tienen movimientos importados? ¿Mostrar cero o omitir?
4. ¿Las categorías 'renta_fija' y 'renta_variable' son solo para registro o también afectan el semáforo 50/30/20?
5. ¿Se quiere alguna alerta cuando el colchón cae por debajo de 2 meses?