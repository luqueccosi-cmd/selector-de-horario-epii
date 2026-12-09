"""Módulo 1: pantalla Mi libreta."""
import plotly.express as px
import streamlit as st

from estilo import AZUL, DORADO, encabezado, metricas, panel
from logica.libreta import (calcular_promedio_ponderado, creditos_aprobados,
                            cursos_aprobados, promedio_por_periodo)

encabezado("MI VIDA ACADÉMICA", "Mi libreta", "Promedio, créditos y notas de tus cursos.")

# La libreta se sube en Cargar datos y queda guardada en session_state
libreta = st.session_state.get("libreta")
if libreta is None:
    with panel("Aún no hay libreta", "libro"):
        st.write("Sube tu libreta en la página **Cargar datos** para ver tu promedio y tus notas.")
        st.page_link("inicio.py", label="Ir a Cargar datos", icon=":material/upload_file:")
    st.stop()

metricas([
    ("meta", "Promedio ponderado", f"{calcular_promedio_ponderado(libreta):.2f}", "Nota × créditos"),
    ("capas", "Créditos aprobados", f"{creditos_aprobados(libreta):g}", "Suma de tus aprobados"),
    ("check", "Cursos aprobados", f"{len(cursos_aprobados(libreta))} de {len(libreta)}", "En tu libreta"),
])

with panel("Nota por curso", "barras"):
    # Barras horizontales para que los nombres largos se lean bien
    grafica = px.bar(libreta, x="nota", y="curso", orientation="h", text="nota", range_x=[0, 20],
                     color_discrete_sequence=[AZUL])
    grafica.add_vline(x=10.5, line_dash="dot", line_color=DORADO, annotation_text="Aprobatoria")
    grafica.update_yaxes(autorange="reversed", title="")
    grafica.update_xaxes(title="")
    grafica.update_layout(margin=dict(l=0, r=10, t=20, b=0), height=max(260, 48 * len(libreta)))
    st.plotly_chart(grafica)

periodos = promedio_por_periodo(libreta)
if len(periodos) > 1:
    with panel("Promedio por periodo", "calendario"):
        st.plotly_chart(px.bar(periodos, x="periodo", y="promedio", text="promedio", range_y=[0, 20],
                               color_discrete_sequence=[AZUL]))

with panel("Detalle de tus cursos", "lista"):
    st.dataframe(libreta[["curso", "nota", "creditos", "condicion", "periodo"]], hide_index=True)
