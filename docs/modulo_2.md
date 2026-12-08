# Módulo 2 – Malla

## Qué hace
Pinta cada curso: verde (aprobado), azul (puedes llevarlo) o gris (bloqueado), y cuenta los créditos que faltan.

## Librerías y funciones clave
- Diccionarios (`nombre -> código`, `código -> estado`) y conjuntos (`<=` subconjunto, `|` unión).
- `pandas`: `isin()`, `sum()`, `itertuples()`.
- `streamlit`: `st.multiselect`, `st.columns`, `st.markdown`, `st.selectbox`.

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
