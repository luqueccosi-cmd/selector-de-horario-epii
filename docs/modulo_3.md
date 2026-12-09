# Módulo 3 – ¿Qué nota necesito?

## Qué hace
Con las notas que ya tienes y el peso de cada evaluación, calcula qué nota necesitas en la que falta para llegar a tu meta.

## Librerías y funciones clave
- `streamlit`: `st.data_editor`, `st.number_input`, `st.metric`.
- `pandas`: `DataFrame`, `isna()`, `iterrows()`.
- Python: `sum`, `try/except ValueError`.

## Flujo
1. Escribes evaluación, peso y nota (vacía la que falta).
2. Se valida: pesos suman 100, notas entre 0 y 20, una sola nota vacía.
3. Se despeja la fórmula.
4. Se muestra la nota y un mensaje (alcanza, no alcanza o ya llegaste).

## Fórmula
meta = (Σ nota × peso + x × peso_falta) / 100  →  **x = (meta × 100 − Σ nota × peso) / peso_falta**

Ejemplo: 12 (30%) y 14 (30%), meta 10.5, final 40% → x = (1050 − 780) / 40 = **6.75**.

## Preguntas que podría hacer el profe
1. **¿Cómo despejaron la fórmula?** Pasando la suma de lo que ya tengo al otro lado y dividiendo entre el peso de la que falta.
2. **¿Qué pasa si sale más de 20?** Se avisa que no alcanza.
3. **¿Y si sale negativa?** Ya llegaste a la meta.
4. **¿Cómo validan los datos?** Con `if` que lanzan `ValueError`; la pantalla lo atrapa con `try/except`.
5. **¿Por qué el cálculo está aparte de la pantalla?** Para probarlo sin Streamlit.
