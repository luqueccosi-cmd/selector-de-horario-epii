# Plan del TIF – App académica EPII UNSA

> **Para Claude Code:** este archivo es el plan maestro del proyecto. Léelo completo antes de escribir código.
> Trabajamos **por fases**. Al terminar cada fase: muestra lo que hiciste, explícalo en pocas líneas y **espera nuestra confirmación** antes de seguir. No avances solo ni cambies algo que ya funciona sin avisar.

---

## 1. Contexto

- Somos un grupo de **6 estudiantes de Ingeniería Industrial (UNSA, Arequipa)**. Es el TIF del curso **Algoritmos y Programación (Python)**.
- Cada integrante expondrá **un módulo** de la app: qué hace, qué librerías usa, sus funciones clave y algunas líneas de código.
- Prioridad: **que funcione, que se vea bien y que lo podamos explicar.** Código simple antes que código sofisticado.
- La app se programa en **Python con Streamlit**, el código vive en **GitHub** y se publica en la nube con **Streamlit Community Cloud** (link público).

## 2. Qué hace la app (6 módulos)

| # | Módulo | Qué hace | Idea clave para explicar |
|---|---|---|---|
| 1 | **Mi libreta** | Sube tu libreta (PDF) → promedio ponderado, créditos aprobados, notas por curso y gráfica | Leer un PDF (pdfplumber + `re`) y calcular con Pandas |
| 2 | **Malla** | Muestra tu malla (2017 o 2025) con cada curso en verde (aprobado), azul (puedes llevarlo) o gris (bloqueado). Créditos faltantes | Prerrequisitos con diccionarios y conjuntos |
| 3 | **¿Qué nota necesito?** | Con tus notas parciales y los pesos del curso, calcula la nota mínima del examen final para aprobar o llegar a una meta | Despejar una fórmula y validar entradas |
| 4 | **Generador de horarios** | Elige cursos, **fija docentes** (ej. Análisis de Datos → Cecilia Cuadros), rellena docentes "POR ASIGNAR" y genera **todas las combinaciones sin cruces**, ordenadas por menos horas libres. Exporta a Excel | `itertools.product` + función `hay_cruce()` |
| 5 | **Horas libres del grupo** | Cada integrante carga su horario y la app muestra en qué horas **todos** están libres para reunirse | Intersección de conjuntos (`&`) |
| 6 | **Aulas libres** | Eliges día y hora → aulas que no tienen clase en ese momento (para estudiar o reunirse) | Filtros de Pandas sobre el plan de funcionamiento |

**Cómo se conectan:**
- Carga de datos (base común) → alimenta a todos los módulos.
- Módulo 2 (cursos habilitados) → le pasa al módulo 4 qué cursos puedes llevar.
- Módulo 4 (horario elegido) → le pasa al módulo 5 tu horario.
- Módulos 1, 3 y 6 funcionan solos.

## 3. Herramientas

| Herramienta | Qué es | Para qué la usamos | Funciones clave |
|---|---|---|---|
| **Python 3.11+** | Lenguaje | Todo el proyecto | `def`, `for`, `if`, diccionarios, conjuntos |
| **Streamlit** | Convierte un archivo Python en página web | Interfaz de los 6 módulos | `st.title`, `st.file_uploader`, `st.selectbox`, `st.multiselect`, `st.data_editor`, `st.metric`, `st.columns`, `st.session_state` |
| **Pandas** | Tablas con código (como Excel) | Cargar, filtrar y calcular | `read_excel`, filtros `df[df["col"] == x]`, `groupby`, `merge`, `sum` |
| **pdfplumber** | Lee texto de PDFs | Leer la libreta (módulo 1) | `pdfplumber.open`, `page.extract_text()` |
| **re** (viene con Python) | Expresiones regulares | Separar cada fila de la libreta en sus campos | `re.match`, `re.findall` |
| **openpyxl** | Leer/escribir Excel | Leer el plan de funcionamiento (formato especial) y exportar horario con colores | `load_workbook`, `PatternFill` |
| **itertools** (viene con Python) | Combinaciones | Generar horarios (módulo 4) | `itertools.product` |
| **Matplotlib** | Gráficas | Notas por curso, horario semanal | `plt.subplots`, `barh`, `bar` |
| **Plotly** | Red interactiva | Solo la malla | `go.Scatter` |
| **Seaborn** | Mapa de calor | Horas libres del grupo | `sns.heatmap` |
| **NumPy** | Arreglos y cálculos | Promedio ponderado, matriz de horas libres | `np.average`, `np.array` |
| **Git + GitHub** | Control de versiones | Trabajar los 6 sin pisarnos | ramas, commits, pull requests |
| **Streamlit Community Cloud** | Hosting gratis para Streamlit | Publicar la app con un link | se conecta al repo de GitHub |

> **No usar Vercel:** Streamlit necesita WebSockets y un servidor encendido; Vercel es serverless y no lo soporta.

`requirements.txt`:
```
streamlit
pandas
pdfplumber
openpyxl
numpy
matplotlib
seaborn
plotly
```

## 4. Datos de entrada

Hay **3 tipos de archivo**. Los oficiales van en `datos/`.

### 4.1 Plan de estudios (malla oficial) → `datos/mallas/mallas_2017_2025.xlsx`

Ya está convertido a Excel desde los PDFs oficiales del Sistema Académico (`plan_438_2017.pdf` y `plan_438_2025.pdf`). Dos hojas: `malla_2025` (71 cursos) y `malla_2017` (69 cursos).

| Columna | Ejemplo | Nota |
|---|---|---|
| plan | 2025 | 2017 o 2025 |
| semestre | 2 | 1 a 10 |
| codigo | 2501209 | 7 dígitos |
| curso | CÁLCULO EN VARIAS VARIABLES | |
| componente | F | D, E, F, G |
| creditos | 5 | |
| prerrequisitos | 2501102 | códigos separados por `;` (vacío si no tiene) |
| creditos_requeridos | 0 | créditos aprobados mínimos para llevarlo (ej. 197 en el X semestre de 2025, 198 en 2017) |
| ht, hs, htp, hp, hl | 3.0, 0, 0, 4.0, 0 | horas teoría, seminario, teórico-práctica, práctica, laboratorio |
| dpto | MS | departamento |
| electivo | True/False | los que tienen `(E)` en el nombre |

Totales: **2025** → 200 créditos obligatorios + 30 de electivos (12 cursos). **2017** → 198 obligatorios + 35 de electivos (14 cursos).

### 4.2 Plan de funcionamiento del semestre → `datos/planes_funcionamiento/plan_funcionamiento_2025A.xlsx`

Archivo oficial de la EPII (ej. `V3_PLAN_DE_FUNCIONAMIENTO_2025-A_EPII_1_20-03-2025.xlsx`). Cada semestre llega uno nuevo; la app debe aceptar cualquiera con el mismo formato.

- Hoja: **`ANEXO 1 (FORMATO DE PLAN DE FUN`** (ignorar las demás).
- Dividido en **bloques**: una fila título (`PRIMER AÑO/PRIMER SEMESTRE`, `TERCER AÑO/QUINTO SEMESTRE`, …), luego una fila de encabezados, luego los cursos. El bloque se repite por grupo (A, B, C, D).
- **Importante:** algunos bloques (ej. noveno semestre) tienen las columnas corridas. El lector **NO debe usar letras de columna fijas**: debe buscar la fila de encabezados de cada bloque (`CÓDIGO`, `NOMBRE ASIGNATURA`, `CRÉD.`, `GRUPO`, `NOMBRE DE DOCENTE(S)`, `Lunes`…`Viernes`) y ubicar las columnas por su nombre. Hay **dos juegos** de columnas Lunes–Viernes: el primero es el horario principal y el segundo un segundo ambiente/laboratorio (soportar ambos).
- **Horas:** cada grupo ocupa **2 filas**. Fila 1 (columna `(Consigne horas de inicio y término)` = `DE`) tiene la **hora de inicio** en la columna del día; fila 2 (= `A`) tiene la **hora de fin** en la misma columna. Ej.: Álgebra Lineal grupo A → martes 10:40–13:10 y viernes 07:00–09:40.
- Docente vacío en ~30 % de los grupos → guardar como `Ingeniero de turno X` (X = letra del grupo, ej. `Ingeniero de turno C`).
- Ignorar filas sin horario o sin código numérico.
- Salida limpia (una fila por bloque de clase):

| plan | semestre | codigo | curso | creditos | grupo | docente | aula | dia | hora_inicio | hora_fin |
|---|---|---|---|---|---|---|---|---|---|---|
| 2025 | 1 | 25101 | ÁLGEBRA LINEAL | 4 | A | Ingeniero de turno A | AULA(401) | Martes | 10:40 | 13:10 |

**Diferencias vistas en 2026-B (el lector debe aceptar ambos formatos):**
- La hoja se llama `Hoja1`: no buscar por nombre de hoja, sino la que tenga encabezados `NOMBRE ASIGNATURA`.
- Encabezados distintos: `CODIGO ` / `CÓDIGO`, `CREDITOS` / `CRÉD.`, `NOMBRE DEL DOCENTE` / `NOMBRE DE DOCENTE(S)` (comparar sin tildes ni espacios).
- Los códigos de la malla 2025 vienen con 7 dígitos (`2501208`), no 5. La regla "empieza con `25`" sigue valiendo.

### 4.3 Libreta de notas (PDF) → la sube cada usuario

- Descargada del sistema UNSA. **PDF digital** (no necesita OCR).
- Columnas: `Nro | Código | Año | Sem | Nombre de la Asignatura | Com | Nota | Condición | Matr | Cred | Periodo`.
- Ejemplo de fila: `1 25001 1 1 ÁLGEBRA LINEAL D 16 Aprobado 1 4.00 2025-A`.
- Termina con `*** TOTAL << 24.00 >> CRED`.
- **Tildes rotas al extraer** (`Ã•LGEBRA`, `CÃ•LCULO`). Corregir con `texto.encode("latin-1").decode("utf-8")`; si falla, dejar el texto como está y normalizar sin tildes.
- Parsear cada fila con `re`: números al inicio, nombre en el medio, y al final `Com Nota Condición Matr Cred Periodo`.
- Puede tener secciones de aprobados y desaprobados: guardar la condición.
- **Privacidad:** la libreta trae nombre y DNI. **No mostrar ni guardar el DNI.** La libreta solo se procesa en memoria.
- Salida: `codigo | curso | anio | semestre | componente | nota | condicion | matricula | creditos | periodo`.
- **Dato de prueba:** con la libreta de ejemplo el promedio ponderado debe dar **371 / 24 = 15.46** y los créditos aprobados **24**.

### 4.4 Dos mallas y códigos que no coinciden

Los estudiantes de semestres altos están en la **malla 2017** y los nuevos en la **malla 2025**. En un mismo plan de funcionamiento aparecen cursos de ambas.

**Detectar la malla por el código:**

| Documento | Malla 2025 | Malla 2017 |
|---|---|---|
| Plan de estudios | `2501101` (7 dígitos, empieza con `25`) | `1701102` (7 dígitos, empieza con `17`) |
| Plan de funcionamiento | `25101` (5 dígitos, empieza con `25`) | `1703132` (igual al plan de estudios) |
| Libreta | `25001` (5 dígitos, empieza con `25`) | empieza con `17` (por confirmar con una libreta real) |

Regla: **código que empieza con `25` → malla 2025; con `17` → malla 2017.** En la pantalla de inicio, mostrar la malla detectada con un selector para corregirla.

**Cruzar cursos entre documentos:** en la malla 2025 el **mismo curso tiene códigos distintos** en cada documento (Álgebra Lineal = `2501101` / `25101` / `25001`). Por eso se cruza por **nombre normalizado**:

```python
def normalizar(nombre):
    # mayúsculas, sin tildes, sin espacios dobles, romanos finales a arábigos (I→1, II→2)
```
Ejemplo: `INGENIERÍA DE MÉTODOS I` y `INGENIERIA DE METODOS 1` → `INGENIERIA DE METODOS 1`.
En la malla 2017 se puede cruzar por código, pero usar la misma función por seguridad. Si un curso no se logra cruzar, mostrarlo en una lista de "no encontrados" (no romper la app).

## 5. Reglas de cálculo

- Notas de 0 a 20. `NOTA_APROBATORIA` como constante en `logica/utilidades.py` (**confirmar valor en el reglamento UNSA**).
- **Promedio ponderado** = Σ(nota × créditos) / Σ(créditos).
- **Curso habilitado** = no aprobado **y** todos sus prerrequisitos aprobados **y** créditos aprobados ≥ `creditos_requeridos`.
- **Cruce de horario:** mismo día y `inicio_A < fin_B` y `inicio_B < fin_A`.
- **Nota necesaria** = (meta × 100 − Σ(nota_i × peso_i)) / peso_final. Si sale > 20 → "no alcanza"; si ≤ 0 → "ya llegaste".
- **Franjas horarias** para módulos 5 y 6: bloques de 10 minutos entre 07:00 y 21:10 (así cualquier hora del plan encaja).

## 6. Detalle de cada módulo

### Módulo 1 – Mi libreta
- Entrada: libreta (PDF) subida en Inicio.
- Muestra: `st.metric` con promedio ponderado, créditos aprobados y n.º de cursos; tabla de cursos; gráfica de barras de nota por curso (Matplotlib); promedio por periodo si hay varios.
- Archivo: `pages/1_Mi_libreta.py`, `logica/libreta.py`.

### Módulo 2 – Malla
- Entrada: libreta + hoja de la malla detectada.
- Muestra: malla por semestres (columnas I–X con `st.columns` o una figura Plotly), cada curso coloreado: verde aprobado, azul habilitado, gris bloqueado; electivos marcados. Al elegir un curso: sus prerrequisitos y qué cursos habilita.
- Créditos aprobados / obligatorios faltantes / electivos aprobados.
- Permite "simular": marcar cursos como aprobados para ver qué se habilita.
- Devuelve a `st.session_state["habilitados"]` la lista de cursos habilitados (la usa el módulo 4).
- Archivo: `pages/2_Malla.py`, `logica/malla.py`.

### Módulo 3 – ¿Qué nota necesito?
- Entrada: el usuario agrega filas (nombre de evaluación, peso %, nota) con `st.data_editor`; la última sin nota es la que falta. Meta (por defecto `NOTA_APROBATORIA`).
- Valida: pesos suman 100, notas entre 0 y 20.
- Muestra: la nota necesaria grande y un mensaje claro.
- Archivo: `pages/3_Que_nota_necesito.py`, `logica/nota.py`.

### Módulo 4 – Generador de horarios
- Entrada: plan de funcionamiento (filtrado por la malla del usuario) + cursos habilitados (sugeridos, pero el usuario puede elegir otros).
- Pasos:
  1. Elegir cursos (`st.multiselect`).
  2. Por curso, elegir docente fijo o "Cualquiera" (`st.selectbox`). Tabla editable para rellenar docentes `POR ASIGNAR`.
  3. Preferencias: día libre, no clases después de cierta hora.
  4. Generar: agrupar por curso → lista de grupos → `itertools.product` → descartar las que tengan `hay_cruce()` o no cumplan preferencias → ordenar por menos horas libres entre clases.
  5. Mostrar el total probado, el total válido y las **mejores 20** como horario semanal a colores (Matplotlib `barh`), con botones anterior/siguiente.
  6. Exportar la elegida a Excel con colores por curso (openpyxl) y guardarla en `st.session_state["mi_horario"]`.
- Si las combinaciones posibles superan 200 000, avisar y pedir fijar docentes o quitar cursos.
- Archivo: `pages/4_Horarios.py`, `logica/horarios.py`.

### Módulo 5 – Horas libres del grupo
- Entrada: horarios de los integrantes. Formas de cargar: (a) "usar mi horario" del módulo 4, (b) subir el Excel exportado por el módulo 4, (c) marcar manualmente en una tabla día × hora.
- Cálculo: cada horario → conjunto de franjas **ocupadas** (`set` de tuplas `(dia, minuto)`); libres = todas − ocupadas; libres comunes = intersección (`&`) de todos.
- Muestra: lista de bloques libres comunes (ej. "Martes 14:00–15:40") y un mapa de calor (Seaborn `sns.heatmap`) de cuántos integrantes están libres en cada franja.
- Archivo: `pages/5_Horas_libres_grupo.py`, `logica/horas_libres.py`.

### Módulo 6 – Aulas libres
- Entrada: plan de funcionamiento (todas las mallas).
- Cálculo: tabla de ocupación aula × día × franja; para el día y hora elegidos, aulas sin clase = todas las aulas conocidas − ocupadas.
- Muestra: aulas libres, y para cada una hasta qué hora sigue libre. Opción "ver ocupación de un aula" (horario semanal del aula).
- Aviso: solo conoce las aulas que aparecen en el plan de funcionamiento.
- Archivo: `pages/6_Aulas_libres.py`, `logica/aulas.py`.

## 7. Estructura del proyecto

**Regla:** `pages/` = lo que se ve (Streamlit). `logica/` = lo que calcula (Python + Pandas, **sin Streamlit**). Así cada uno explica su lógica por separado y se puede probar sin la interfaz.

```
tif-app-academica/
├── app.py                        # Inicio: subir libreta, detectar malla, cargar datos en session_state
├── pages/
│   ├── 1_Mi_libreta.py
│   ├── 2_Malla.py
│   ├── 3_Que_nota_necesito.py
│   ├── 4_Horarios.py
│   ├── 5_Horas_libres_grupo.py
│   └── 6_Aulas_libres.py
├── logica/
│   ├── utilidades.py             # normalizar(), horas↔minutos, NOTA_APROBATORIA, detectar_malla()
│   ├── lector_libreta.py         # PDF → DataFrame (base común)
│   ├── lector_plan.py            # plan de funcionamiento y mallas → DataFrames (base común)
│   ├── libreta.py                # módulo 1
│   ├── malla.py                  # módulo 2
│   ├── nota.py                   # módulo 3
│   ├── horarios.py               # módulo 4
│   ├── horas_libres.py           # módulo 5
│   └── aulas.py                  # módulo 6
├── datos/
│   ├── README.md                 # dónde va cada archivo
│   ├── mallas/mallas_2017_2025.xlsx
│   ├── planes_funcionamiento/plan_funcionamiento_2025A.xlsx
│   ├── ejemplos/libreta_ficticia.pdf   # libreta inventada para pruebas
│   └── privado/libretas/         # libretas reales (NO se suben)
├── docs/
│   ├── base_comun.md
│   ├── modulo_1.md … modulo_6.md
│   └── resumen_librerias.md
├── .streamlit/config.toml        # colores del tema
├── .gitignore                    # incluye datos/privado/ y *.pdf reales
├── requirements.txt
└── README.md                     # cómo instalar, correr y publicar
```

## 8. Trabajo en equipo con GitHub

- Un repositorio en GitHub (`tif-app-academica`), rama principal `main`.
- **Una rama por módulo:** `modulo-1-libreta`, `modulo-2-malla`, `modulo-3-nota`, `modulo-4-horarios`, `modulo-5-horas-libres`, `modulo-6-aulas`. Cada integrante toca **solo sus dos archivos** (`pages/…` y `logica/…`) y su `docs/modulo_X.md`.
- La **base común** (`app.py`, `utilidades.py`, `lector_libreta.py`, `lector_plan.py`) se hace primero en la rama `base-comun` y se une a `main` antes de empezar los módulos.
- Cuando un módulo funciona: pull request a `main`, otro integrante lo revisa y se une.
- **Streamlit Community Cloud** conectado al repo: cada vez que se actualiza `main`, la app publicada se actualiza sola.
- **Privacidad:** no subir libretas reales al repo (son datos personales). Para pruebas usar la libreta ficticia.

## 9. Fases de trabajo

> En **cada fase**, Claude Code debe:
> 1. Escribir código con **comentarios en español solo en las partes principales** (qué hace cada función y las líneas clave, sobre todo donde se usa una librería). No comentar cada línea.
> 2. Crear o actualizar el `docs/` del módulo con: qué hace, librerías y funciones clave, flujo en 3–5 pasos y **5 preguntas que podría hacer el profe, con respuesta**.
> 3. Hacer commit con mensaje `Fase X: <nombre>`.
> 4. Probar con `streamlit run app.py` y **esperar nuestra confirmación**.

| Fase | Qué se hace | Rama |
|---|---|---|
| **0** | Crear repo, entorno virtual, `requirements.txt`, `app.py` con "Hola", `.gitignore`, README. **Publicar ya en Streamlit Cloud** para comprobar que funciona en la nube | `main` |
| **1** | **Base común:** `utilidades.py`, `lector_plan.py` (plan de funcionamiento + mallas), `lector_libreta.py`, pantalla de Inicio (subir libreta, detectar malla, mostrar resumen de datos cargados), libreta ficticia de prueba | `base-comun` |
| **2** | Módulo 1 – Mi libreta | `modulo-1-libreta` |
| **3** | Módulo 2 – Malla | `modulo-2-malla` |
| **4** | Módulo 3 – ¿Qué nota necesito? | `modulo-3-nota` |
| **5** | Módulo 4 – Generador de horarios | `modulo-4-horarios` |
| **6** | Módulo 5 – Horas libres del grupo | `modulo-5-horas-libres` |
| **7** | Módulo 6 – Aulas libres | `modulo-6-aulas` |
| **8** | Integración: estilo uniforme (tema en `.streamlit/config.toml`), pruebas con datos reales, mensajes de error claros, `docs/resumen_librerias.md`, guion de exposición (orden 1 → 6) y publicación final | `main` |

> Las fases 2–7 pueden hacerse en paralelo (cada integrante en su rama) una vez terminada la fase 1.

## 10. Reglas para Claude Code

- **No avanzar de fase sin confirmación.** Antes de cambiar algo que ya funciona, explicar qué y por qué.
- Código simple: funciones con `def`, **sin clases** salvo que sea indispensable (y avisar antes).
- Nombres de variables y funciones **en español** y descriptivos (`calcular_promedio_ponderado`, `hay_cruce`, `aulas_libres`).
- `logica/` no importa Streamlit; `pages/` llama a las funciones de `logica/`.
- Cada función con un comentario corto al inicio: qué recibe, qué hace, qué devuelve.
- Manejo de errores con `try/except` y mensajes claros (`st.error`, `st.warning`): PDF que no es libreta, Excel con otro formato, cursos que no se cruzan, nota fuera de 0–20, demasiadas combinaciones.
- No agregar librerías fuera de la sección 3 sin preguntar.
- Debe correr en **Windows con VS Code** y en **Streamlit Community Cloud**.
- Nunca mostrar ni guardar el DNI de la libreta.

## 11. Pendientes

- [x] Libreta real (malla 2025), plan de funcionamiento 2025-A, planes de estudio 2017 y 2025.
- [ ] Una **libreta de malla 2017** para confirmar el formato de sus códigos.
- [ ] **Cuántos créditos de electivos** hay que aprobar para egresar en cada malla.
- [ ] **Nota aprobatoria** según el reglamento UNSA.
- [ ] Plan de funcionamiento **2026-A** cuando salga (la app debe aceptarlo sin cambiar código).
- [ ] Confirmar con el profesor que acepta Streamlit.
- [ ] Asignar un integrante por módulo y quién arma la base común.
- [ ] Fecha de entrega y de exposición.
