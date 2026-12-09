"""Módulo 6: pantalla Aulas libres."""
from datetime import datetime, time

import pandas as pd
import plotly.express as px
import streamlit as st

from estilo import encabezado, metricas, panel
from logica.aulas import aulas_libres, horario_aula, tabla_ocupacion
from logica.utilidades import DIAS, minutos_a_hora

encabezado("HORARIOS Y AULAS", "Aulas libres",
           "Elige un día y una hora y te mostramos qué aulas no tienen clase.")

plan = st.session_state.get("plan")
if plan is None:
    with panel("Falta el plan de funcionamiento", "puerta"):
        st.write("Carga el plan de funcionamiento en **Cargar datos** para ver las aulas.")
        st.page_link("inicio.py", label="Ir a Cargar datos", icon=":material/upload_file:")
    st.stop()

# --- Aulas libres en un momento ---
with panel("Busca un aula libre", "puerta"):
    uno, dos, tres = st.columns(3)
    dia = uno.selectbox("Día", DIAS)
    hora = dos.time_input("Hora", time(10, 0), step=600)  # step en segundos: 10 minutos
    duracion = tres.slider("Que siga libre al menos (minutos)", 10, 240, 60, step=10)
    st.caption("Solo se conocen las aulas que aparecen en el plan de funcionamiento.")

    try:
        libres = aulas_libres(plan, dia, hora.hour * 60 + hora.minute, duracion)
        if libres:
            metricas([("puerta", "Aulas libres", len(libres), f"{dia} a las {hora:%H:%M}")])
            st.dataframe(pd.DataFrame([(aula, minutos_a_hora(hasta)) for aula, hasta in libres],
                                      columns=["aula", "libre hasta"]), hide_index=True)
        else:
            st.warning("No hay aulas libres con esas condiciones. Prueba con menos minutos.")
    except ValueError as error:
        st.error(str(error))

# --- Ocupación de un aula ---
with panel("Ocupación de un aula", "calendario"):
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
