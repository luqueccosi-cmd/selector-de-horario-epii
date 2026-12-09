# Módulo 1 – Mi libreta

## Qué hace
Muestra el promedio ponderado, los créditos aprobados y las notas por curso.

## Librerías y funciones clave
- `pandas`: filtrar `libreta[libreta["nota"] >= NOTA_APROBATORIA]`, `sum()`, `groupby()`.
- `streamlit`: `st.metric`, `st.columns`, `st.dataframe`, `st.session_state`.
- `matplotlib`: `plt.barh` y `plt.bar` (en `graficos.py`). `numpy`: `np.average` para el promedio ponderado.

## Flujo
1. Toma la libreta que se subió en Inicio.
2. Calcula promedio = Σ(nota × créditos) / Σ(créditos).
3. Filtra los aprobados y suma sus créditos.
4. Muestra los números, la gráfica y la tabla.

## Preguntas que podría hacer el profe
1. **¿Por qué ponderado y no simple?** Porque un curso de 5 créditos pesa más que uno de 2.
2. **¿El promedio incluye desaprobados?** Sí, se calcula con todos los cursos de la libreta.
3. **¿Qué pasa si no subo la libreta?** Se muestra un aviso y `st.stop()` detiene la página.
4. **¿Qué hace `groupby`?** Separa la tabla en un grupo por periodo.
5. **¿Por qué los cálculos están en `logica/`?** Para probarlos sin la interfaz y explicarlos por separado.
