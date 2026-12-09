"""Módulo 3: pantalla ¿Qué nota necesito?"""
import pandas as pd
import streamlit as st

from logica.nota import calcular_nota_necesaria
from logica.utilidades import NOTA_APROBATORIA
from estilo import aplicar_estilo

st.set_page_config(page_title="¿Qué nota necesito?", page_icon="🧮", layout="centered")
aplicar_estilo()
st.title("¿Qué nota necesito?")
st.write("Llena tus evaluaciones. **Deja vacía la nota de la que te falta.**")

ejemplo = pd.DataFrame({
    "evaluación": ["Parcial 1", "Parcial 2", "Examen final"],
    "peso (%)": [30.0, 30.0, 40.0],
    "nota": [12.0, 14.0, None],
})
# num_rows="dynamic" permite agregar y borrar filas
tabla = st.data_editor(ejemplo, num_rows="dynamic", hide_index=True)
meta = st.number_input("Nota que quieres sacar", 0.0, 20.0, float(NOTA_APROBATORIA), step=0.5)

try:
    evaluaciones = [(fila["peso (%)"], None if pd.isna(fila["nota"]) else fila["nota"])
                    for _, fila in tabla.dropna(subset=["peso (%)"]).iterrows()]
    necesaria, mensaje = calcular_nota_necesaria(evaluaciones, meta)
    st.metric("Nota necesaria", f"{necesaria:.2f}")
    if necesaria > 20:
        st.error(mensaje)
    elif necesaria <= 0:
        st.success(mensaje)
    else:
        st.info(mensaje)
except ValueError as error:
    st.warning(str(error))
