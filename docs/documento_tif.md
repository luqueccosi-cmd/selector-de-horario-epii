"Año de la Esperanza y el Fortalecimiento de la Democracia"

**UNIVERSIDAD NACIONAL DE SAN AGUSTÍN DE AREQUIPA**
**FACULTAD DE INGENIERÍA DE PRODUCCIÓN Y SERVICIOS**
**ESCUELA PROFESIONAL DE INGENIERÍA INDUSTRIAL**

# LIBRERÍAS EN PYTHON APLICADAS A LA GESTIÓN ACADÉMICA DE INGENIERÍA INDUSTRIAL: CASO APLICACIÓN WEB «APP ACADÉMICA EPII»

**CURSO:** Algoritmos y Programación
**DOCENTE:** Edwin Eduardo Estremadoyro Escobar
**GRUPO:** «D»

**INTEGRANTES:**
Choque Chancolla, Maricielo · Flores Farje, Cesar Fernando · Layme Aguilar, Luz Angela · Luque Ccosi, Jhosep Manuel · Mamani Huahuachampi, Diego Armando · Maquera Condori, Adriana Milen · Pari Ccolloccollo, Diago Andrei

Semestre 2026-B — Arequipa, Perú

> **Borrador.** Los números de este documento salen de la aplicación real (datos de ejemplo, sin datos personales). Los textos entre corchetes `[ ]` son capturas o datos que el grupo debe completar.

---

## ÍNDICE

1. Introducción
2. Caso aplicativo: App académica EPII
   2.1. Descripción del contexto
   2.2. Descripción del conjunto de datos
   2.3. Indicadores de la aplicación
3. NumPy
4. Pandas
5. Matplotlib
6. Seaborn
7. Interoperabilidad con Excel
8. Resultados del caso aplicativo
9. Conclusiones
Referencias
Anexos

---

## 1. Introducción

La información que un estudiante necesita para organizar su semestre está repartida en documentos distintos: la libreta de notas en PDF, la malla curricular, el plan de funcionamiento en Excel y el horario de matrícula. Reunirla para decidir qué cursos llevar, cuándo estudiar o qué nota falta para aprobar exige trabajo manual y es propenso a errores.

Python ofrece un ecosistema de librerías que permite leer esos archivos, calcular indicadores y presentarlos de forma visual dentro de un mismo procedimiento reproducible (McKinney, 2022). En este trabajo se aplican NumPy para el cálculo numérico con arreglos, pandas para la gestión de datos tabulares, Matplotlib y Seaborn para la visualización, y openpyxl para la lectura y escritura de archivos de Excel, que son las librerías del curso. Además, el proyecto usa Streamlit para la interfaz web, pdfplumber para leer la libreta en PDF y Plotly para una sola gráfica interactiva (la malla curricular).

El objetivo general es analizar la aplicación de estas librerías en el procesamiento y la visualización de los datos académicos de un estudiante de Ingeniería Industrial, mediante una aplicación web de seis módulos: libreta, malla, cálculo de nota necesaria, generador de horarios, horas libres del grupo y aulas libres. Los objetivos específicos son:

- Leer y limpiar la libreta (PDF), la malla (Excel) y el plan de funcionamiento (Excel).
- Calcular indicadores académicos con NumPy y pandas.
- Representar los resultados con Matplotlib y Seaborn.
- Exportar el horario elegido a Excel con el formato de la matrícula.

El código se organizó en dos capas: la carpeta `logica/`, con funciones de Python que no dependen de la interfaz (se pueden probar solas), y las pantallas, que solo muestran los resultados.

---

## 2. Caso aplicativo: App académica EPII

### 2.1. Descripción del contexto

La Escuela Profesional de Ingeniería Industrial de la UNSA organiza cada semestre su oferta de cursos en un plan de funcionamiento. Cada estudiante sigue una malla curricular (existen la malla 2017 y la malla 2025) con prerrequisitos entre cursos, y se matricula en grupos con horario y aula definidos.

#### 2.1.1. Módulos de la aplicación

| Módulo | Qué resuelve |
|---|---|
| Mi libreta | Promedio ponderado, créditos y notas por curso |
| Malla | Qué cursos aprobó, cuáles puede llevar y cómo se conectan por prerrequisitos |
| ¿Qué nota necesito? | La nota que falta en una evaluación para llegar a la nota deseada |
| Horarios | Combinaciones de grupos sin cruces de horario, con descarga en Excel |
| Horas libres del grupo | Bloques en que todos los integrantes de un grupo de trabajo están libres |
| Aulas libres | Aulas sin clase en un día y hora |

Además, la aplicación tiene cuentas de usuario (registro e ingreso con contraseña cifrada) y permite guardar el progreso en un archivo.

#### 2.1.2. Problema a analizar

¿Cómo puede un estudiante, a partir de sus propios archivos, saber con rapidez qué cursos puede llevar, qué horarios armar sin cruces y cuándo coincidir con sus compañeros, sin hacerlo a mano?

### 2.2. Descripción del conjunto de datos

#### 2.2.1. Variables del dataset

Se trabaja con tres fuentes:

| Fuente | Formato | Tamaño en el caso | Variables principales |
|---|---|---|---|
| Libreta de notas | PDF | 1 fila por curso cursado (ejemplo ficticio: 5 cursos) | código, curso, nota, créditos, condición, periodo |
| Malla curricular | Excel | Malla 2025: 71 cursos; malla 2017: 69 cursos | semestre, código, curso, créditos, prerrequisitos, electivo |
| Plan de funcionamiento 2026-B | Excel | 286 bloques de clase, 34 cursos, 42 docentes, 15 aulas | curso, grupo, docente, aula, día, hora_inicio, hora_fin |

De los 286 bloques del plan, 174 corresponden a la malla 2017 y 112 a la malla 2025.

#### 2.2.2. Datos faltantes

- **Docente sin asignar:** 100 bloques del plan no tienen docente. Siguiendo el plan de funcionamiento, se rellenan como «Ingeniero de turno X», donde X es la letra del grupo.
- **Aula sin asignar:** 8 bloques figuran como «SIN AULA». No se cuentan como aulas conocidas.
- **Texto del PDF:** la libreta trae algunos caracteres mal codificados (por ejemplo «Ã(cid:129)» en lugar de «Á»); se corrigen al leer el archivo.
- **Privacidad:** el DNI de la libreta nunca se lee ni se guarda.

### 2.3. Indicadores de la aplicación

#### 2.3.1. Promedio ponderado

Se calcula con las notas y los créditos de cada curso:

$$\text{Promedio} = \frac{\sum (\text{nota}_i \times \text{créditos}_i)}{\sum \text{créditos}_i}$$

#### 2.3.2. Créditos aprobados y avance de malla

Suma de créditos de los cursos con nota mayor o igual a la nota aprobatoria (10.5) y su porcentaje respecto del total de créditos obligatorios de la malla (200).

#### 2.3.3. Nota necesaria

Dadas las evaluaciones con su peso y la nota deseada, la nota que falta en la evaluación pendiente es:

$$\text{nota necesaria} = \frac{\text{meta} - \sum (\text{peso}_i \times \text{nota}_i)}{\text{peso pendiente}}$$

#### 2.3.4. Horas libres y aulas libres

- **Horas libres de un horario:** minutos sin clase entre la primera y la última clase de cada día.
- **Bloques libres en común:** franjas de 10 minutos en que ningún integrante tiene clase, unidas en bloques de duración mínima.
- **Aulas libres:** aulas del plan sin clase en un día y hora, con el tiempo que siguen libres.

---

## 3. NumPy

### 3.1. Definición y características

#### 3.1.1. Definición

NumPy es la librería base de Python para el cálculo numérico. Su objeto central es el arreglo multidimensional (`ndarray`), que almacena elementos del mismo tipo en un bloque continuo de memoria (Harris et al., 2020).

#### 3.1.2. Características principales

- Arreglos homogéneos de una o más dimensiones.
- Operaciones vectorizadas: se aplican a todos los elementos sin escribir ciclos.
- Funciones de agregación (suma, promedio, máximo, desviación estándar) y álgebra lineal.
- Es la base sobre la que funcionan pandas, Matplotlib y Seaborn.

#### 3.1.3. Instalación e importación

```bash
pip install numpy
```

```python
import numpy as np
```

### 3.2. Arrays, dimensiones, indexación y slicing

#### 3.2.1. Creación de arrays

```python
notas = np.array([14, 12, 17, 15, 16])
creditos = np.array([4, 5, 4, 3, 3])
```

#### 3.2.2. Dimensiones y forma (`ndim`, `shape`, `reshape`)

En la aplicación, el mapa de calor de horas libres es una matriz con una fila por franja de 10 minutos y una columna por día:

```python
matriz = np.array([[conteo[(dia, m)] for dia in DIAS] for m in minutos])
matriz.shape   # (franjas, 5)
```

#### 3.2.3. Indexación

`matriz[0, 2]` devuelve cuántos integrantes están libres en la primera franja del miércoles.

#### 3.2.4. Slicing

`matriz[:, 0]` selecciona toda la columna del lunes; `minutos[::6]` toma una etiqueta por hora (6 franjas de 10 minutos).

### 3.3. Operaciones vectorizadas

#### 3.3.1. Operaciones aritméticas entre arrays

```python
puntos = notas * creditos          # producto elemento a elemento
```

#### 3.3.2. Aplicación: cálculo del promedio ponderado

```python
promedio = np.average(libreta["nota"], weights=libreta["creditos"])
```

`np.average` con el parámetro `weights` calcula exactamente la fórmula de la sección 2.3.1. Con la libreta de ejemplo (5 cursos, 19 créditos) el resultado es **14.58**.

### 3.4. Agregaciones y matrices

#### 3.4.1. Funciones de agregación (`sum`, `mean`, `max`, `min`, `std`)

`creditos.sum()` devuelve el total de créditos; `notas.mean()`, el promedio simple; `notas.max()`, la mejor nota.

#### 3.4.2. Agregación por ejes (`axis`)

`matriz.sum(axis=0)` suma por columna (total de franjas libres por día); `matriz.sum(axis=1)`, por fila.

#### 3.4.3. Matriz de ocupación por franja y día

Es la matriz de la sección 3.2.2: cada celda guarda el número de integrantes libres. Sus valores van de 0 a la cantidad de integrantes.

#### 3.4.4. Operaciones con matrices

`matriz == len(integrantes)` produce una matriz de verdadero/falso con las franjas en que todos están libres; ese resultado es la base para encontrar los bloques comunes.

### 3.5. Comparación entre NumPy y ciclos

#### 3.5.1. Cálculo con ciclo `for`

```python
suma = peso = 0
for nota, cred in zip(notas, creditos):
    suma += nota * cred
    peso += cred
promedio = suma / peso
```

#### 3.5.2. Cálculo vectorizado con NumPy

```python
promedio = np.average(notas, weights=creditos)
```

#### 3.5.3. Comparación de tiempos de ejecución

Con 200 000 registros de notas y créditos generados al azar, ambos métodos dan el mismo resultado (9.9959):

| Método | Tiempo |
|---|---|
| Ciclo `for` | 0.267 s |
| NumPy (`np.average`) | 0.0043 s |

La versión con NumPy fue unas **62 veces más rápida** en el equipo de prueba. Los tiempos dependen de la máquina; lo importante es el orden de magnitud.

---

## 4. Pandas

### 4.1. Definición y características

#### 4.1.1. Definición

pandas es una librería para manipular y analizar datos tabulares. Ofrece dos estructuras: `Series` (una columna etiquetada) y `DataFrame` (una tabla con filas y columnas) (McKinney, 2010).

#### 4.1.2. Características principales

- Lectura y escritura de CSV, Excel y otros formatos.
- Selección y filtrado por condiciones.
- Manejo de datos faltantes.
- Agrupación y agregación (`groupby`).

#### 4.1.3. Instalación e importación

```bash
pip install pandas
```

```python
import pandas as pd
```

### 4.2. Series y DataFrame

#### 4.2.1. Series

Una columna de la libreta, como `libreta["nota"]`, es una `Series`.

#### 4.2.2. DataFrame

La libreta completa es un `DataFrame` con las columnas `codigo`, `curso`, `anio`, `semestre`, `componente`, `nota`, `condicion`, `matricula`, `creditos` y `periodo`. La malla tiene 15 columnas, entre ellas `semestre`, `prerrequisitos` y `electivo`.

### 4.3. Lectura de archivos CSV y Excel

#### 4.3.1. Función `read_csv()`

Se usa para archivos de texto separados por comas. En este proyecto, la malla y el plan vienen en Excel, por lo que no fue necesaria.

#### 4.3.2. Función `read_excel()`

```python
malla = pd.read_excel(ruta, sheet_name=f"malla_{anio}",
                      dtype={"codigo": str, "prerrequisitos": str})
```

La malla (2017 o 2025) se lee con `read_excel`, indicando la hoja y forzando que el código y los prerrequisitos sean texto. El plan de funcionamiento, en cambio, tiene un formato de horario (clases repartidas por día en una cuadrícula) y se recorre con openpyxl hasta construir un `DataFrame` limpio de 286 filas y 11 columnas.

#### 4.3.3. Exploración inicial (`head`, `info`, `describe`)

`plan.head()` muestra las primeras filas; `plan.info()`, los tipos de datos; `plan.describe()`, estadísticos de las columnas numéricas.

### 4.4. Selección y filtros

#### 4.4.1. Selección de columnas

`libreta[["curso", "nota", "creditos"]]` es la tabla que se muestra en la pantalla «Mi libreta».

#### 4.4.2. Selección con `loc` e `iloc`

```python
plan.loc[plan["aula"] != "SIN AULA", "aula"]    # aulas conocidas
malla.iloc[0]                                   # primera fila
```

#### 4.4.3. Filtros con condiciones

```python
def cursos_aprobados(libreta):
    return libreta[libreta["nota"] >= NOTA_APROBATORIA]

plan = plan[plan["plan"] == 2025]               # solo cursos de la malla 2025
```

### 4.5. Transformación, ordenamiento y datos faltantes

#### 4.5.1. Creación de columnas calculadas

Al leer la libreta, la columna de créditos se convierte a número decimal y se extrae el periodo (por ejemplo «2025-A») con una expresión regular:

```python
tabla["creditos"] = tabla["creditos"].astype(float)
```

#### 4.5.2. Ordenamiento con `sort_values()`

```python
habilitados.sort_values("semestre")
```

#### 4.5.3. Detección de datos faltantes

En el plan de funcionamiento hay 100 bloques sin docente (de 286) y 8 sin aula. En la malla, los cursos sin prerrequisitos llegan como celdas vacías (`NaN`).

#### 4.5.4. Tratamiento de datos faltantes (`fillna`, `dropna`)

```python
malla["prerrequisitos"] = malla["prerrequisitos"].fillna("")
```

`fillna("")` convierte los vacíos de prerrequisitos en texto vacío, que luego se separa por `;` para obtener un conjunto de códigos. Para el docente y el aula no se descartan filas (`dropna` eliminaría clases reales): se reemplazan por valores definidos, como indica el plan de funcionamiento:

```python
docente = docente or f"Ingeniero de turno {grupo}"
aula = aula or "SIN AULA"
```

### 4.6. Agrupación (`groupby`) y agregaciones

#### 4.6.1. Funcionamiento de `groupby()`

Separa la tabla en un grupo por valor de una columna, aplica una operación a cada grupo y reúne los resultados.

#### 4.6.2. Agregaciones con `agg()`

#### 4.6.3. Indicadores por periodo

```python
filas = [{"periodo": periodo, "promedio": round(calcular_promedio_ponderado(grupo), 2)}
         for periodo, grupo in libreta.groupby("periodo")]
```

Calcula el promedio ponderado de cada periodo (2025-A, 2025-B, …) y alimenta el gráfico «Promedio por periodo».

---

## 5. Matplotlib

### 5.1. Qué es Matplotlib

#### 5.1.1. Definición

Matplotlib es la librería de referencia de Python para crear gráficos bidimensionales (Hunter, 2007).

#### 5.1.2. Origen y características

Surgió para ofrecer en Python un entorno de gráficos con una interfaz familiar para usuarios de MATLAB. Permite personalizar casi todos los elementos de una figura y guardarla en distintos formatos.

#### 5.1.3. Instalación e importación de `pyplot`

```bash
pip install matplotlib
```

```python
import matplotlib.pyplot as plt
```

### 5.2. Estructura de un gráfico

#### 5.2.1. Figure y Axes

`Figure` es el lienzo completo; `Axes` es el área donde se dibujan los datos, con sus ejes, título y leyenda.

#### 5.2.2. Funciones `plt.figure()` y `plt.subplots()`

```python
figura, ejes = plt.subplots(figsize=(9, 4))
```

Todas las gráficas de la aplicación se crean con `plt.subplots()` y se devuelven desde funciones del archivo `graficos.py`.

#### 5.2.3. Mostrar y guardar gráficos (`show`, `savefig`)

En una aplicación web no se usa `plt.show()`: la figura se entrega a Streamlit con `st.pyplot(figura)` y luego se libera con `plt.close(figura)`. Para guardar un archivo se usaría `figura.savefig("grafico.png")`.

### 5.3. Principios básicos de visualización

#### 5.3.1. Título, etiquetas y leyenda

Cada gráfica va dentro de un panel con título; los nombres de curso hacen de etiquetas del eje y; el horario incluye una leyenda con el color de cada curso.

#### 5.3.2. Uso del color y las escalas

Se definió una paleta única (azul institucional, dorado y colores de apoyo) para que todas las gráficas se vean de la misma familia. La línea de la nota aprobatoria se resalta en dorado.

#### 5.3.3. Elección del gráfico adecuado

| Dato | Gráfico elegido | Motivo |
|---|---|---|
| Nota por curso (nombres largos) | Barras horizontales | Los nombres largos se leen mejor en el eje vertical |
| Promedio por periodo | Barras verticales | Pocos periodos, comparación directa |
| Horario semanal | Tabla de rectángulos (formato de la matrícula) | Es el formato que el estudiante ya conoce |

#### 5.3.4. Ejemplo de gráfico bien y mal diseñado

`[Figura: gráfico de notas con paleta, etiquetas y línea de aprobatoria, frente a una versión sin etiquetas ni escala.]`

### 5.4. Gráfico de líneas

#### 5.4.1. Sintaxis de `plt.plot()`

```python
ejes.plot(periodos, promedios, marker="o")
```

#### 5.4.2. Personalización (color, marker, linestyle)

Parámetros `color`, `marker` y `linestyle`. La línea punteada de la nota aprobatoria usa `linestyle=":"`.

#### 5.4.3. Aplicación

El proyecto no necesitó un gráfico de líneas: la evolución por periodo se muestra con barras. Un gráfico de líneas sería adecuado si se registraran más periodos.

### 5.5. Gráfico de barras

#### 5.5.1. Sintaxis de `plt.bar()` y `plt.barh()`

```python
barras = ejes.barh(libreta["curso"], libreta["nota"], color=AZUL)
ejes.bar_label(barras, padding=3)
```

#### 5.5.2. Personalización

`bar_label` escribe el valor al final de cada barra; `invert_yaxis()` pone el primer curso arriba; `set_xlim(0, 20)` fija la escala de notas; `axvline(10.5)` marca la nota aprobatoria.

#### 5.5.3. Aplicación: nota por curso

`[Figura: gráfico «Nota por curso» de la pantalla Mi libreta.]`

El **horario semanal** se dibuja con otro recurso de Matplotlib: cada celda de la tabla es un `Rectangle` y cada clase de varias franjas es un rectángulo más alto (celda combinada); los textos se colocan con `ejes.text`. La cuadrícula de datos (una fila por franja, una columna por día) se arma antes con un `DataFrame` de pandas. Así la pantalla reproduce el formato del horario de la matrícula.

### 5.6. Gráfico de dispersión

#### 5.6.1. Sintaxis de `plt.scatter()`

```python
ejes.scatter(x, y, s=tamanos, color=color)
```

#### 5.6.2. Personalización

`s` controla el tamaño y `marker` la forma. En la red de la malla (hecha con Plotly) el tamaño del círculo representa los créditos y el rombo marca los electivos.

#### 5.6.3. Aplicación

`[Figura: red de la malla curricular.]` Esta es la única gráfica hecha con Plotly, porque permite mostrar el nombre del curso al pasar el mouse.

### 5.7. Histograma

#### 5.7.1. Sintaxis de `plt.hist()`

```python
ejes.hist(notas, bins=10)
```

#### 5.7.2. Número de intervalos (`bins`)

Pocos intervalos ocultan la forma de la distribución; demasiados la vuelven ruidosa.

#### 5.7.3. Aplicación

`[Propuesta: histograma de la distribución de notas de una libreta con más cursos.]` No está implementado en la versión actual.

---

## 6. Seaborn

### 6.1. Definición y características

#### 6.1.1. Definición

Seaborn es una librería de visualización estadística construida sobre Matplotlib (Waskom, 2021).

#### 6.1.2. Diferencias con Matplotlib

Matplotlib exige configurar cada elemento del gráfico; Seaborn ofrece gráficos estadísticos completos con una sola función y estilos por defecto más cuidados, y se integra con los `DataFrame` de pandas.

#### 6.1.3. Instalación e importación

```bash
pip install seaborn
```

```python
import seaborn as sns
```

### 6.2. Diagrama de caja (boxplot)

#### 6.2.1. Interpretación de un boxplot

La caja va del primer al tercer cuartil; la línea interna es la mediana; los bigotes muestran el rango y los puntos aislados son valores atípicos.

#### 6.2.2. Aplicación

`[Propuesta: boxplot de notas por componente (D, F, …).]` No está implementado en la versión actual.

### 6.3. Mapa de calor (heatmap)

#### 6.3.1. Matriz de correlación

Un mapa de calor colorea cada celda de una matriz según su valor. Con `df.corr()` se obtendría una matriz de correlación.

#### 6.3.2. Aplicación: horas libres del grupo

```python
sns.heatmap(np.array(matriz), ax=ejes, cmap=colores, vmin=0, vmax=integrantes,
            xticklabels=DIAS, yticklabels=6)
```

La matriz (sección 3.2.2) tiene una fila por franja de 10 minutos y una columna por día; el color indica cuántos integrantes están libres: crema (nadie) a azul (todos).

`[Figura: mapa de calor de horas libres del grupo.]`

---

## 7. Interoperabilidad con Excel

### 7.1. Pandas y openpyxl

#### 7.1.1. Qué es openpyxl

openpyxl es una librería para leer y escribir archivos de Excel (`.xlsx`) desde Python; permite controlar hojas, celdas, estilos y celdas combinadas.

#### 7.1.2. Lectura de archivos Excel

La malla se lee con `pd.read_excel` (que usa openpyxl como motor para los `.xlsx`) y el plan de funcionamiento se recorre directamente con `openpyxl.load_workbook(archivo, data_only=True)`, porque su formato es una cuadrícula de horario y no una tabla simple.

#### 7.1.3. Exportación

El horario elegido se exporta con openpyxl para reproducir el formato de la matrícula: cabecera con C.U.I., nombre, fecha y escuela; una fila por franja de 50 minutos y una columna por día; cada clase en una celda combinada:

```python
hoja.merge_cells(start_row=filas[0], start_column=columna,
                 end_row=filas[-1], end_column=columna)
celda = hoja.cell(row=filas[0], column=columna, value=f"{curso}\n({aula}) Grupo {grupo}")
celda.font, celda.alignment = negrita, centrado
```

El archivo incluye también una hoja `datos`, con una fila por clase, que el módulo «Horas libres del grupo» puede volver a leer.

### 7.2. Flujo completo: Excel → Python → indicadores → gráficos → Excel

#### 7.2.1. Carga de datos

Libreta (PDF con pdfplumber), malla (Excel con pandas) y plan (Excel con openpyxl).

#### 7.2.2. Cálculo de indicadores

Promedio ponderado (NumPy), cursos habilitados según prerrequisitos (conjuntos de Python), combinaciones de horarios sin cruces (`itertools.product`).

#### 7.2.3. Generación de gráficos

Matplotlib (notas y horario), Seaborn (horas libres) y Plotly (malla).

#### 7.2.4. Exportación de resultados a Excel

Horario con el formato de la matrícula (openpyxl).

---

## 8. Resultados del caso aplicativo

### 8.1. Indicadores

Con la **libreta de ejemplo ficticia** (5 cursos aprobados) y la malla 2025:

| Indicador | Resultado |
|---|---|
| Promedio ponderado | 14.58 |
| Créditos aprobados | 19 de 200 obligatorios (9.5 %) |
| Cursos aprobados | 5 |
| Cursos que puede llevar a continuación | 18 |

**Nota necesaria:** con un primer parcial de 12 (30 %), un segundo parcial de 14 (30 %) y una meta de 10.5, el examen final (40 %) debe ser de al menos **6.75**.

**Generador de horarios** (plan 2026-B, malla 2025), con cuatro cursos de ejemplo: Análisis de datos 1, Física 1, Fundamentos de la ciencia de datos y Geometría descriptiva.

| Dato | Valor |
|---|---|
| Grupos disponibles por curso | 4, 5, 4 y 4 |
| Combinaciones posibles | 320 |
| Combinaciones sin cruces | 159 |
| Horarios mostrados (los mejores) | 20 |
| Tiempo de cálculo | menos de 0.01 s |

**Horas libres del grupo:** con dos horarios de ejemplo y un mínimo de 60 minutos, se encontraron 12 bloques libres en común.

**Aulas libres:** el plan 2026-B tiene 15 aulas conocidas; un lunes a las 10:00, con al menos 60 minutos libres, hay 4 aulas disponibles.

### 8.2. Interpretación de los gráficos

- **Nota por curso:** permite ver de un vistazo qué cursos están por encima o por debajo de la línea aprobatoria.
- **Horario semanal:** muestra la distribución de las clases en la semana con el formato de la matrícula; las celdas vacías son las horas libres.
- **Mapa de calor:** las zonas azules son franjas en que todos están libres; las crema, donde nadie lo está; los tonos intermedios, donde solo algunos coinciden.
- **Red de la malla:** los cursos verdes son los aprobados, los azules los que se pueden llevar y los grises los bloqueados por prerrequisitos.

### 8.3. Propuesta de mejora

- Publicar la aplicación para que los estudiantes la usen desde el celular.
- Guardar el progreso en una base de datos en línea, de modo que las cuentas no se pierdan al reiniciar el servicio.
- Incorporar el histograma y el boxplot de notas.
- Probar la lectura con libretas de la malla 2017 de más estudiantes.

---

## 9. Conclusiones

1. NumPy permitió calcular el promedio ponderado con una sola función y, en la prueba con 200 000 registros, resultó unas 62 veces más rápido que el ciclo `for`.
2. pandas fue la base del trabajo con datos: leyó el plan de 286 bloques, filtró por malla, agrupó por periodo y trató los datos faltantes de docente y aula.
3. Matplotlib y Seaborn permitieron representar las notas, el horario semanal y la disponibilidad del grupo con un estilo visual uniforme.
4. openpyxl hizo posible exportar el horario con el mismo formato de la matrícula, lo que lo vuelve utilizable fuera de la aplicación.
5. Separar la lógica (`logica/`) de la interfaz facilitó probar cada algoritmo por separado y repartir el trabajo entre los integrantes.

---

## Referencias

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., … Oliphant, T. E. (2020). Array programming with NumPy. *Nature, 585*(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55

McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61.

McKinney, W. (2022). *Python for data analysis* (3.ª ed.). O'Reilly Media.

Waskom, M. L. (2021). seaborn: statistical data visualization. *Journal of Open Source Software, 6*(60), 3021. https://doi.org/10.21105/joss.03021

NumPy Developers. (s. f.). *NumPy documentation*. https://numpy.org/doc/

pandas development team. (s. f.). *pandas documentation*. https://pandas.pydata.org/docs/

Matplotlib Development Team. (s. f.). *Matplotlib documentation*. https://matplotlib.org/stable/

openpyxl Project. (s. f.). *openpyxl documentation*. https://openpyxl.readthedocs.io/

Streamlit. (s. f.). *Streamlit documentation*. https://docs.streamlit.io/

> Revisar el formato APA que exige el curso y agregar la fuente del plan de funcionamiento y de la malla curricular de la Escuela.

---

## Anexos

- **Anexo A.** Estructura del proyecto (carpetas `logica/`, `pages/`, `docs/`).
- **Anexo B.** Capturas de pantalla de los seis módulos. `[completar]`
- **Anexo C.** Código de `hay_cruce` y `generar_horarios` (módulo Horarios):

```python
def hay_cruce(bloques_a, bloques_b):
    """¿Algún bloque de una lista se pisa con uno de la otra?"""
    for dia_a, inicio_a, fin_a, _ in bloques_a:
        for dia_b, inicio_b, fin_b, _ in bloques_b:
            # mismo día y cada uno empieza antes de que el otro termine
            if dia_a == dia_b and inicio_a < fin_b and inicio_b < fin_a:
                return True
    return False
```

- **Anexo D.** Archivo de Excel exportado con el horario. `[completar]`
- **Anexo E.** Reparto de módulos por integrante (ver `docs/guion_exposicion.md`).
