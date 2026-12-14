"""Módulo 3: pantalla ¿Qué nota necesito?"""
import pandas as pd
import streamlit as st

from estilo import encabezado, panel, resultado
from logica.nota import calcular_nota_necesaria, combinaciones, recomendaciones
from logica.utilidades import NOTA_APROBATORIA

encabezado("MI VIDA ACADÉMICA", "¿Qué nota necesito?",
           "Con tus notas y el peso de cada evaluación, calcula lo que te falta para aprobar.")

izquierda, derecha = st.columns([1.5, 1])

with izquierda:
    with panel("Tus evaluaciones", "lista"):
        st.caption("Llena tus notas. **Deja vacías las que te faltan**: pueden ser una, dos o más.")
        ejemplo = pd.DataFrame({
            "evaluación": ["Examen 1", "Continua 1", "Examen 2", "Continua 2", "Examen 3", "Continua 3"],
            "peso (%)": [16.67, 16.67, 16.67, 16.67, 16.66, 16.66],
            "nota": [12.0, 14.0, 13.0, 15.0, None, None],
        })
        # num_rows="dynamic" permite agregar y borrar filas
        tabla = st.data_editor(ejemplo, num_rows="dynamic", hide_index=True)
        meta = st.number_input("Nota que quieres sacar", 0.0, 20.0, float(NOTA_APROBATORIA), step=0.5)

necesaria = None
with derecha:
    with panel("Resultado", "meta"):
        try:
            filas = tabla.dropna(subset=["peso (%)"])
            evaluaciones = [(fila["peso (%)"], None if pd.isna(fila["nota"]) else fila["nota"])
                            for _, fila in filas.iterrows()]
            necesaria, mensaje = calcular_nota_necesaria(evaluaciones, meta)
            tono = "malo" if necesaria > 20 else "ok" if necesaria <= 0 else "alerta"
            resultado("Nota necesaria", f"{necesaria:.2f}", mensaje, tono)
        except ValueError as error:
            st.warning(str(error))

if necesaria is not None:
    animo, consejos = recomendaciones(necesaria)
    with panel("Recomendaciones", "check"):
        st.subheader(f"💪 {animo}")
        for consejo in consejos:
            st.markdown(f"- {consejo}")

    pendientes = list(filas.loc[filas["nota"].isna(), "evaluación"])
    if len(pendientes) == 2 and necesaria <= 20:
        with panel("Otras formas de llegar", "lista"):
            primera, segunda = [str(nombre or "la otra") for nombre in pendientes]
            st.caption(f"No tienen que ser iguales: según lo que saques en {primera}, esto necesitas en {segunda}.")
            st.dataframe(pd.DataFrame(combinaciones(evaluaciones, meta),
                                      columns=[f"Si sacas en {primera}", f"Necesitas en {segunda}"]),
                         hide_index=True)
