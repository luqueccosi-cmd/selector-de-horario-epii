# Resumen de librerías

Todas se instalan con `pip install -r requirements.txt`.

| Librería | Qué es | Dónde se usa en la app | Funciones clave |
|---|---|---|---|
| **Streamlit** | Interfaz web en Python | Todas las pantallas (`pages/`, `app.py`, `inicio.py`) | `st.navigation`, `st.file_uploader`, `st.data_editor`, `st.download_button`, `st.pyplot`, `st.session_state` |
| **pandas** | Tablas de datos (DataFrame) | Leer libreta, malla y plan; filtros, agrupaciones y tablas de horario | `DataFrame`, `read_excel`, `groupby`, filtros con condiciones, `sort_values` |
| **NumPy** | Arreglos y cálculos numéricos | Promedio ponderado | `np.average(..., weights=)` |
| **Matplotlib** | Gráficas | Notas por curso y promedio por periodo | `plt.subplots`, `barh`, `bar`, `bar_label`, `axvline` |
| **Seaborn** | Gráficas estadísticas sobre Matplotlib | Cuadrícula de horas libres del grupo | `sns.heatmap` |
| **Plotly** | Gráficas interactivas | Solo la red de la malla (pasar el mouse sobre un curso) | `go.Figure`, `go.Scatter` |
| **openpyxl** | Leer y escribir Excel | Leer el plan de funcionamiento; exportar el horario con el formato de la matrícula | `load_workbook`, `merge_cells`, `Border`, `Font` |
| **pdfplumber** | Leer texto de PDF | Leer la libreta de notas y el horario de la matrícula | `pdfplumber.open`, `extract_text`, `find_tables` |

## De la biblioteca estándar de Python (no se instalan)
`json` (guardar progreso), `re` (expresiones regulares),
`itertools.product` (combinaciones de horarios), `datetime` y `zoneinfo` (fecha y hora de Lima),
`pathlib`, `io`, `textwrap`.

## Regla del proyecto
La carpeta `logica/` **no importa Streamlit**: son funciones normales de Python que se pueden probar solas.
`graficos.py` y `estilo.py` son la capa visual.
