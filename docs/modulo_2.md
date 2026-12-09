# Módulo 2 – Malla

## Qué hace
Pinta cada curso: verde (aprobado), azul (puedes llevarlo) o gris (bloqueado), y cuenta los créditos que faltan.

## Librerías y funciones clave
- Diccionarios (`nombre -> código`, `código -> estado`) y conjuntos (`<=` subconjunto, `|` unión).
- `pandas`: `isin()`, `sum()`, `itertuples()`.
- `streamlit`: `st.multiselect`, `st.columns`, `st.markdown`, `st.selectbox`.

## Vista de red
Cada curso es un nodo (círculo, o rombo si es electivo) en la columna de su semestre; cada prerrequisito es una línea del previo al curso. Al elegir un curso se resalta en dorado toda su cadena: lo que hay que aprobar antes y lo que desbloquea después.
- `aristas_prerrequisitos()`: lista de pares (previo, curso).
- `cadena_de_cursos()`: recorre los prerrequisitos de los prerrequisitos (recorrido de un grafo con una lista de pendientes).
- `posiciones_red()`: ordena cada columna cerca de sus prerrequisitos para que se crucen menos líneas.
- `plotly.graph_objects`: `Scatter` para las líneas y para los nodos (la malla es la única gráfica con Plotly: se ve mejor y se puede pasar el mouse).

## Flujo
1. Cruza la libreta con la malla por nombre normalizado.
2. Para cada curso revisa prerrequisitos y créditos requeridos.
3. Pinta la malla por semestres.
4. Guarda los cursos habilitados para el módulo 4.

## Preguntas que podría hacer el profe
1. **¿Cómo saben si puedo llevar un curso?** Si sus prerrequisitos son un subconjunto de mis aprobados y tengo los créditos que pide.
2. **¿Por qué cruzan por nombre y no por código?** El mismo curso tiene códigos distintos en la libreta y en la malla.
3. **¿Por qué usan conjuntos?** No repiten elementos y permiten comparar con `<=` en una línea.
4. **¿Qué es "simular"?** Agregar cursos al conjunto de aprobados para ver qué se desbloquea.
5. **¿Qué pasa si un curso no se encuentra?** Se muestra un aviso y la app sigue.
6. **¿Qué es la vista de red?** Un grafo: los cursos son nodos y los prerrequisitos son aristas. Resaltar un curso es recorrer el grafo hacia atrás y hacia adelante.
