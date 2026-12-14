# Guion de exposición

Cada integrante explica **su módulo**: qué hace, qué archivo de `logica/` usa, qué librería aparece y una demo corta.
Regla: si no lo puedes explicar con tus palabras, no está terminado.

## Quién explica qué (en orden de exposición, unos 90 segundos cada uno)

| # | Integrante | Explica | Archivos |
|---|---|---|---|
| 1 | Choque Chancolla, Maricielo | Presentación, Cargar datos y ¿Qué nota necesito? | `inicio.py`, `logica/nota.py`, `pages/3_Que_nota_necesito.py` |
| 2 | Flores Farje, Cesar Fernando | Mi libreta | `logica/lector_libreta.py`, `logica/libreta.py`, `pages/1_Mi_libreta.py` |
| 3 | Pari Ccolloccollo, Diago Andrei | Malla | `logica/malla.py`, `pages/2_Malla.py` |
| 4 | Luque Ccosi, Jhosep Manuel | Horarios | `logica/horarios.py`, `pages/4_Horarios.py` |
| 5 | Mamani Huahuachampi, Diego Armando | Horas libres del grupo | `logica/horas_libres.py`, `pages/5_Horas_libres_grupo.py`, `mapa_libres` en `graficos.py` |
| 6 | Maquera Condori, Adriana Milen | Plan de funcionamiento y Aulas libres | `logica/lector_plan.py`, `logica/aulas.py`, `pages/6_Aulas_libres.py` |
| 7 | Layme Aguilar, Luz Angela | Inicio, guardar progreso, diseño y cierre | `pages/0_Panel.py`, `logica/progreso.py`, `app.py`, `estilo.py` |

## Qué dice cada uno
1. **Maricielo:** el problema (la información está dispersa), cómo se suben la libreta y el plan, y cómo se despeja la nota que falta.
2. **Cesar:** `pdfplumber` saca el texto del PDF, `re` separa cada curso y `np.average` calcula el promedio ponderado.
3. **Diago:** se puede llevar un curso si sus prerrequisitos son un subconjunto de los aprobados (`<=`) y hay créditos suficientes.
4. **Jhosep:** ver «Tu parte», abajo.
5. **Diego:** `esta_libre` revisa minuto a minuto, `tabla_libres` anota quién está libre y `sns.heatmap` lo pinta.
6. **Adriana:** `openpyxl` recorre el Excel del plan fila por fila; un aula está libre si no tiene clase en esas franjas.
7. **Luz:** el resumen del Inicio, el archivo `.json` del progreso y las conclusiones. De `estilo.py` basta decir que da colores y tarjetas.

## Orden
1. Maricielo presenta y hace la demo de cargar datos.
2. Siguen los demás en el orden de la tabla.
3. Luz cierra: cómo está organizado (`logica/` → `pages/` → `estilo.py` y `graficos.py`), qué aprendimos y mejoras futuras (guardar el progreso en la nube, elegir el grupo de cada curso).

## Tu parte: Horarios (Jhosep)
- **Idea:** elegir cursos y mostrar todas las combinaciones de grupos que no se cruzan.
- **Algoritmo:** `armar_grupos` junta las clases de cada grupo; `itertools.product` genera todas las combinaciones;
  `hay_cruce` compara bloques (mismo día y cada uno empieza antes de que el otro termine); se descartan los que se cruzan.
- **Orden:** se ordenan por horas libres entre clases y se muestran los mejores 20.
- **Límite:** `LIMITE_COMBINACIONES` evita que la app se cuelgue con demasiadas combinaciones.
- **Docente sin asignar:** aparece como «Ingeniero de turno X».
- **Excel:** `exportar_excel` usa openpyxl (celdas combinadas, bordes) con el formato de la matrícula.
- **Demo:** elegir 3 o 4 cursos → generar → pasar entre opciones → descargar el Excel.

## Preguntas que pueden hacer
- *¿Por qué `logica/` no usa Streamlit?* Para probar los algoritmos sin la interfaz y poder explicarlos solos.
- *¿Dónde se guardan los datos personales?* La libreta se procesa en memoria; no hay cuentas ni base de datos, y el progreso se descarga al equipo de la persona.
- *¿Por qué Plotly en la malla?* Es la única gráfica interactiva (pasar el mouse); el resto usa Matplotlib y Seaborn.
