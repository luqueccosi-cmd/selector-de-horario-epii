# Módulo 4 – Generador de horarios

## Qué hace
Con los cursos que eliges (y opcionalmente el docente de cada uno), prueba todas las combinaciones de grupos, descarta las que tienen cruces y muestra las 20 con menos horas libres entre clases. Se puede exportar a Excel.

## Librerías y funciones clave
- `itertools.product`: todas las combinaciones (un grupo por curso).
- `hay_cruce()`: dos bloques se cruzan si son el mismo día y `inicio_A < fin_B` y `inicio_B < fin_A`.
- `pandas`: `groupby` para armar los grupos de cada curso.
- `pandas`: `DataFrame` con una fila por franja y una columna por día. `matplotlib`: `Rectangle` y `text` dibujan la tabla igual que la matrícula, con celdas combinadas (en `graficos.py`, `horario_matricula`).
- `openpyxl`: Excel con celdas combinadas y `PatternFill`.
- `streamlit`: `multiselect`, `selectbox`, `button`, `download_button`, `session_state`.

## Flujo
1. Eliges cursos (por defecto, los que la Malla dice que puedes llevar).
2. Fijas docente o "Cualquiera", y preferencias (día libre, hora máxima).
3. `product` genera las combinaciones; se descartan las que se cruzan o no cumplen preferencias.
4. Se ordenan por minutos libres entre clases y se muestran las mejores 20.
5. "Usar este horario" lo guarda para el módulo 5; "Descargar" lo exporta a Excel.

## Preguntas que podría hacer el profe
1. **¿Cuántas combinaciones hay?** El producto del número de grupos de cada curso (4 cursos con 4 grupos = 256). Si pasa de 200 000 se pide fijar docentes.
2. **¿Cómo detectan un cruce?** Mismo día y cada bloque empieza antes de que el otro termine.
3. **¿Por qué no se cruzan dos clases que terminan y empiezan a la misma hora?** Porque se usa `<` estricto.
4. **¿Cómo ordenan los horarios?** Por la suma de huecos entre clases de cada día, de menor a mayor.
5. **¿Para qué sirve fijar el docente?** Reduce los grupos de ese curso y por tanto las combinaciones.
