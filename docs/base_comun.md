# Base común

## Qué hace
Lee los tres tipos de archivo (mallas, plan de funcionamiento y libreta) y los convierte en tablas que usan los 6 módulos.

## Librerías y funciones clave
- `pdfplumber.open`, `page.extract_text()`: sacar el texto de la libreta.
- `re.compile`, `match`, `groupdict()`: separar cada fila en sus campos.
- `openpyxl.load_workbook`, `iter_rows`: recorrer el plan de funcionamiento.
- `pandas.read_excel`, `DataFrame`: tablas.
- `st.file_uploader`, `st.session_state`: subir archivos y compartir datos entre páginas.

## Flujo
1. En «Cargar datos» se sube la libreta y se detecta la malla (código `25…` o `17…`).
2. Se carga la hoja de esa malla.
3. Se lee el plan de funcionamiento bloque por bloque, ubicando las columnas por su nombre.
4. Todo queda en `st.session_state`: `libreta`, `malla`, `malla_anio`, `plan`.

## Preguntas que podría hacer el profe
1. **¿Por qué no usan columnas fijas (A, B, C)?** Porque cada semestre y algunos bloques tienen las columnas corridas; buscamos cada una por su encabezado.
2. **¿Cómo saben la hora de fin de una clase?** Cada grupo ocupa 2 filas: la primera tiene el inicio y la segunda el fin. Los laboratorios van en filas aparte, sin código, y se juntan con el curso de arriba.
3. **¿Por qué las tildes salían mal?** El PDF guarda el texto en UTF-8 pero se lee como otra codificación; lo reconvertimos a bytes y lo decodificamos bien.
4. **¿Qué es `session_state`?** La memoria de la sesión: Streamlit vuelve a ejecutar el código en cada clic y esto conserva los datos.
5. **¿Guardan el DNI?** No. Se lee de la cabecera de la libreta solo para ponerlo en el Excel del horario, queda en la memoria de la sesión y se borra al salir. El archivo de progreso no lo incluye.
