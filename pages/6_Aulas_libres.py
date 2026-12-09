"""Módulo 6: pantalla Aulas libres."""
from datetime import datetime, time

import plotly.express as px
import pandas as pd
import streamlit as st

from logica.aulas import aulas_libres, horario_aula, tabla_ocupacion
from logica.utilidades import DIAS, hora_a_minutos, minutos_a_hora
from estilo import aplicar_estilo

st.set_page_config(page_title="Aulas libres", page_icon="🏫", layout="wide")
aplicar_estilo()
st.title("Aulas libres")

plan = st.session_state.get("plan")
if plan is None:
    st.warning("Primero carga el plan de funcionamiento en Inicio.")
    st.stop()
st.caption("Solo se conocen las aulas que aparecen en el plan de funcionamiento.")

# --- Aulas libres en un momento ---
uno, dos, tres = st.columns(3)
dia = uno.selectbox("Día", DIAS)
hora = dos.time_input("Hora", time(10, 0), step=600)  # step en segundos: 10 minutos
duracion = tres.slider("Que siga libre al menos (minutos)", 10, 240, 60, step=10)

try:
    minuto = hora.hour * 60 + hora.minute
    libres = aulas_libres(plan, dia, minuto, duracion)
    if libres:
        st.success(f"{len(libres)} aulas libres el {dia} a las {hora:%H:%M}.")
        tabla = pd.DataFrame([(aula, minutos_a_hora(hasta)) for aula, hasta in libres],
                             columns=["aula", "libre hasta"])
        st.dataframe(tabla, hide_index=True)
    else:
        st.warning("No hay aulas libres con esas condiciones. Prueba con menos minutos.")
except ValueError as error:
    st.error(str(error))

# --- Ocupación de un aula ---
st.header("Ocupación de un aula")
aula = st.selectbox("Aula", sorted(tabla_ocupacion(plan)))
clases = horario_aula(plan, aula)
if clases.empty:
    st.info("Esta aula no tiene clases.")
else:
    # px.timeline necesita fechas: usamos un día cualquiera y solo mostramos la hora
    grafica_datos = clases.assign(
        desde=clases["hora_inicio"].map(lambda h: datetime.strptime(f"2000-01-01 {h}", "%Y-%m-%d %H:%M")),
        hasta=clases["hora_fin"].map(lambda h: datetime.strptime(f"2000-01-01 {h}", "%Y-%m-%d %H:%M")))
    grafica = px.timeline(grafica_datos, x_start="desde", x_end="hasta", y="dia", color="curso",
                          text="grupo", category_orders={"dia": DIAS})
    grafica.update_yaxes(autorange="reversed", title="")
    grafica.update_xaxes(tickformat="%H:%M", title="")
    st.plotly_chart(grafica)
    st.dataframe(clases, hide_index=True)
