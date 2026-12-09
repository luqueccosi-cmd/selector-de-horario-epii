"""Módulo 1: pantalla Mi libreta."""
import plotly.express as px
import streamlit as st

from logica.libreta import (calcular_promedio_ponderado, creditos_aprobados,
                            cursos_aprobados, promedio_por_periodo)
from estilo import aplicar_estilo

st.set_page_config(page_title="Mi libreta", page_icon="📘", layout="wide")
aplicar_estilo()
st.title("Mi libreta")

# La libreta se sube en Inicio y queda guardada en session_state
libreta = st.session_state.get("libreta")
if libreta is None:
    st.warning("Primero sube tu libreta en la pantalla de Inicio.")
    st.page_link("app.py", label="Ir a Inicio", icon="🏠")
    st.stop()

uno, dos, tres = st.columns(3)
uno.metric("Promedio ponderado", f"{calcular_promedio_ponderado(libreta):.2f}")
dos.metric("Créditos aprobados", f"{creditos_aprobados(libreta):g}")
tres.metric("Cursos aprobados", f"{len(cursos_aprobados(libreta))} de {len(libreta)}")

st.subheader("Nota por curso")
# Barras horizontales para que los nombres largos se lean bien
grafica = px.bar(libreta, x="nota", y="curso", orientation="h", text="nota", range_x=[0, 20])
grafica.update_yaxes(autorange="reversed", title="")
st.plotly_chart(grafica)

periodos = promedio_por_periodo(libreta)
if len(periodos) > 1:
    st.subheader("Promedio por periodo")
    st.plotly_chart(px.bar(periodos, x="periodo", y="promedio", text="promedio", range_y=[0, 20]))

st.subheader("Detalle")
st.dataframe(libreta[["curso", "nota", "creditos", "condicion", "periodo"]], hide_index=True)
