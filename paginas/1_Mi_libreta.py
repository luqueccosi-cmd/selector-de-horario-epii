"""Módulo 1: pantalla Mi libreta."""
import matplotlib.pyplot as plt
import streamlit as st

from estilo import encabezado, metricas, panel
from graficos import grafico_notas, grafico_periodos
from logica.utilidades import NOTA_APROBATORIA
from logica.libreta import (calcular_promedio_ponderado, creditos_aprobados,
                            cursos_aprobados, promedio_por_periodo, resumen_por_periodo)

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

with panel("Mi recorrido semestre por semestre", "birrete"):
    resumen = resumen_por_periodo(libreta)
    st.dataframe(resumen, hide_index=True)
    # una pestaña por semestre, con sus cursos
    for pestana, periodo in zip(st.tabs(list(resumen["periodo"])), resumen["periodo"]):
        with pestana:
            del_periodo = libreta[libreta["periodo"] == periodo]
            st.dataframe(del_periodo[["curso", "nota", "creditos", "condicion"]], hide_index=True)

with panel("Nota por curso", "barras"):
    figura = grafico_notas(libreta, NOTA_APROBATORIA)
    st.pyplot(figura)
    plt.close(figura)

periodos = promedio_por_periodo(libreta)
if len(periodos) > 1:
    with panel("Promedio por periodo", "calendario"):
        figura = grafico_periodos(periodos)
        st.pyplot(figura)
        plt.close(figura)

with panel("Detalle de tus cursos", "lista"):
    st.dataframe(libreta[["curso", "nota", "creditos", "condicion", "periodo"]], hide_index=True)
