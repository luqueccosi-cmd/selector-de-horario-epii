# Panel y guardado de progreso

## Qué hace
- **Panel:** resumen con tarjetas: avance de la malla, créditos, cursos que puedes llevar, próximas clases y accesos.
- **Guardar progreso:** descarga un archivo `.json` con tus notas, malla y horario elegido. Al volver, lo cargas y retomas. No hay cuentas ni servidor.

## Librerías y funciones clave
- `json.dumps` / `json.loads`: escribir y leer el archivo (`logica/progreso.py`).
- `pandas`: `to_dict("records")` y `DataFrame(...)` para convertir la libreta.
- `zoneinfo.ZoneInfo("America/Lima")`: la hora de Lima (en la nube el servidor usa otra zona).
- `streamlit`: `download_button`, `file_uploader`, `session_state`, `columns`, `container(border=True)`.
- `html.escape`: los textos de las tarjetas se escapan para que un archivo con HTML no altere la página.

## Flujo
1. En "Cargar datos" subes la libreta y eliges malla y plan.
2. "Guardar mi progreso" crea el JSON con `crear_progreso()`.
3. Otro día: en «Retomar mi progreso guardado» lee el archivo con `leer_progreso()`, valida y restaura la sesión.
4. El Panel calcula todo con los mismos datos de la sesión.

## Qué se guarda y qué no
Se guarda: cursos y notas, malla, nombre que escribiste, horario elegido y cursos simulados. **No** se guardan el C.U.I., el nombre completo ni el DNI leídos de la libreta: solo quedan en la sesión para el Excel del horario.

## Preguntas que podría hacer el profe
1. **¿Por qué un archivo y no una cuenta?** Una cuenta exige servidor, base de datos y seguridad de contraseñas, y guardaría datos personales. El archivo queda en el computador de cada estudiante.
2. **¿Qué es JSON?** Un formato de texto para guardar listas y diccionarios; Python lo convierte con `json`.
3. **¿Qué pasa si el archivo está dañado?** `leer_progreso` valida la versión, la malla y las columnas, y muestra un mensaje claro.
4. **¿Por qué las tuplas se guardan como listas?** JSON no tiene tuplas; al leer, `tuple(bloque)` las recupera.
5. **¿Cómo se calcula el avance?** Créditos obligatorios aprobados entre el total de obligatorios de la malla.
