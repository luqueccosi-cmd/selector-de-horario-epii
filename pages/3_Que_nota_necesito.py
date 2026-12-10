"""Módulo 3: pantalla ¿Qué nota necesito?"""
import pandas as pd
import streamlit as st

from estilo import encabezado, panel, resultado
from logica.nota import calcular_nota_necesaria
from logica.utilidades import NOTA_APROBATORIA

encabezado("MI VIDA ACADÉMICA", "¿Qué nota necesito?",
           "Con tus notas y el peso de cada evaluación, calcula lo que te falta para aprobar.")

izquierda, derecha = st.columns([1.5, 1])

with izquierda:
    with panel("Tus evaluaciones", "lista"):
        st.caption("Llena tus evaluaciones. **Deja vacía la nota de la que te falta.**")
        ejemplo = pd.DataFrame({
            "evaluación": ["Examen 1", "Continua 1", "Examen 2", "Continua 2", "Examen 3", "Continua 3"],
            "peso (%)": [16.67, 16.67, 16.67, 16.67, 16.66, 16.66],
            "nota": [12.0, 14.0, 13.0, 15.0, None, 14.0],
        })
        # num_rows="dynamic" permite agregar y borrar filas
        tabla = st.data_editor(ejemplo, num_rows="dynamic", hide_index=True)
        meta = st.number_input("Nota que quieres sacar", 0.0, 20.0, float(NOTA_APROBATORIA), step=0.5)

with derecha:
    with panel("Resultado", "meta"):
        try:
            evaluaciones = [(fila["peso (%)"], None if pd.isna(fila["nota"]) else fila["nota"])
                            for _, fila in tabla.dropna(subset=["peso (%)"]).iterrows()]
            necesaria, mensaje = calcular_nota_necesaria(evaluaciones, meta)
            tono = "malo" if necesaria > 20 else "ok" if necesaria <= 0 else "alerta"
            resultado("Nota necesaria", f"{necesaria:.2f}", mensaje, tono)
        except ValueError as error:
            st.warning(str(error))
