# Guion de exposición

Cada integrante explica **su módulo**: qué hace, qué archivo de `logica/` usa, qué librería aparece y una demo corta.
Regla: si no lo puedes explicar con tus palabras, no está terminado.

## Quién explica qué

| Módulo | Archivos | Libs principales | Responsable |
|---|---|---|---|
| Mi libreta | `logica/lector_libreta.py`, `logica/libreta.py`, `pages/1_Mi_libreta.py` | pdfplumber, pandas, NumPy, Matplotlib | por asignar |
| Malla | `logica/malla.py`, `pages/2_Malla.py` | pandas, conjuntos (`set`), Plotly | por asignar |
| ¿Qué nota necesito? | `logica/nota.py`, `pages/3_Que_nota_necesito.py` | pandas (`data_editor`) | por asignar |
| **Horarios** | `logica/horarios.py`, `logica/lector_plan.py`, `pages/4_Horarios.py` | `itertools.product`, openpyxl, Matplotlib | **Jhosep Luque** |
| Horas libres del grupo | `logica/horas_libres.py`, `pages/5_Horas_libres_grupo.py` | conjuntos, NumPy, Seaborn | por asignar |
| Aulas libres | `logica/aulas.py`, `pages/6_Aulas_libres.py` | pandas, Matplotlib | por asignar |
| Cuentas, progreso y diseño | `logica/cuentas.py`, `logica/progreso.py`, `estilo.py`, `bienvenida.py` | sqlite3, hashlib, json | por asignar |

Integrantes: Choque Chancolla, Maricielo · Flores Farje, Cesar Fernando · Layme Aguilar, Luz Angela ·
Luque Ccosi, Jhosep Manuel · Mamani Huahuachampi, Diego Armando · Maquera Condori, Adriana Milen ·
Pari Ccolloccollo, Diago Andrei.

## Orden sugerido (unos 10 minutos)
1. Presentación y problema: la información del estudiante está dispersa (libreta, malla, plan, horarios).
2. Demo de punta a punta: crear cuenta → cargar datos → Inicio.
3. Un módulo por integrante, en el orden de la tabla.
4. Arquitectura en una diapositiva: `logica/` (algoritmos) → `pages/` (pantallas) → `estilo.py` y `graficos.py` (presentación).
5. Cierre: qué aprendimos y mejoras futuras (cuentas en la nube, publicar en Streamlit Cloud).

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
- *¿Dónde se guardan los datos personales?* La libreta se procesa en memoria; solo las cuentas (correo y contraseña cifrada) van a un archivo local.
- *¿Por qué Plotly en la malla?* Es la única gráfica interactiva (pasar el mouse); el resto usa Matplotlib y Seaborn.
