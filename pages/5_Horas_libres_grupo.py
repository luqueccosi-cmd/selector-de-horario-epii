"""Módulo 5: pantalla Horas libres del grupo."""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from estilo import encabezado, metricas, panel
from graficos import mapa_libres
from logica.horas_libres import (bloques_libres, libres_comunes, ocupadas_desde_excel, ocupadas_desde_pdf,
                                 ocupadas_desde_horario, ocupadas_desde_tabla, tabla_libres)
from logica.utilidades import DIAS

encabezado("HORARIOS Y AULAS", "Horas libres del grupo",
           "Carga el horario de cada integrante y verás cuándo todos están libres.")

HORAS = [f"{h:02d}:00" for h in range(7, 21)]
opciones = ["Subir horario (PDF o Excel)", "Marcar a mano"]
if "mi_horario" in st.session_state:
    opciones.insert(0, "Usar mi horario (módulo Horarios)")

nombres, ocupadas = [], []
with panel("Integrantes del grupo", "grupo"):
    cantidad = st.number_input("¿Cuántos integrantes?", 2, 8, 2)
    columnas = st.columns(2)
    for i in range(cantidad):
        with columnas[i % 2].container(border=True):
            nombre = st.text_input("Nombre", f"Integrante {i + 1}", key=f"nombre_{i}")
            forma = st.radio("¿Cómo cargas su horario?", opciones, key=f"forma_{i}", horizontal=True)
            try:
                if forma.startswith("Usar"):
                    libres = ocupadas_desde_horario(st.session_state["mi_horario"])
                elif forma.startswith("Subir"):
                    archivo = st.file_uploader("Horario de la matrícula (PDF) o Excel de la app", type=["pdf", "xlsx"],
                                               key=f"archivo_{i}")
                    if archivo is None:
                        libres = None
                    elif archivo.name.lower().endswith(".pdf"):
                        libres = ocupadas_desde_pdf(archivo)
                    else:
                        libres = ocupadas_desde_excel(archivo)
                else:
                    st.caption("Marca las horas en que tiene clase.")
                    vacia = pd.DataFrame(False, index=HORAS, columns=DIAS)
                    tabla = st.data_editor(vacia, key=f"tabla_{i}")
                    libres = ocupadas_desde_tabla(tabla)
            except Exception as error:
                st.error(f"No se pudo leer el horario: {error}")
                libres = None
            if libres is None:
                st.caption("⏳ Falta cargar su horario.")
            else:
                nombres.append(nombre)
                ocupadas.append(libres)

if len(ocupadas) < 2:
    st.info("Carga al menos 2 horarios para ver las horas libres.")
    st.stop()

with panel("Horas libres del grupo", "calendario"):
    st.caption("En cada casilla salen **los que están libres**. Cuanto más fuerte el verde, más son. "
               "En blanco, todos tienen clase.")
    # Como en LettuceMeet: se marca a quiénes ver (al inicio, todos)
    ver_nombres, ver_ocupadas = [], []
    for i in range(len(nombres)):
        if st.checkbox(f"Ver a {nombres[i]}", value=True, key=f"ver_{i}"):
            ver_nombres.append(nombres[i])
            ver_ocupadas.append(ocupadas[i])
    if not ver_nombres:
        st.info("Marca al menos un integrante.")
        st.stop()

    cuantos, quienes = tabla_libres(ver_nombres, ver_ocupadas)
    figura = mapa_libres(cuantos, quienes, len(ver_nombres))
    st.pyplot(figura)
    plt.close(figura)

with panel("Cuándo están todos libres", "grupo"):
    minimo = st.slider("Duración mínima del bloque (minutos)", 30, 240, 60, step=30)
    bloques = bloques_libres(libres_comunes(ocupadas), minimo)
    if bloques:
        metricas([("grupo", "Integrantes", len(ocupadas), "con horario cargado"),
                  ("calendario", "Bloques libres en común", len(bloques), f"de al menos {minimo} min")])
        st.dataframe(pd.DataFrame(bloques, columns=["día", "desde", "hasta", "minutos"]), hide_index=True)
    else:
        st.warning("No hay ningún bloque en que todos estén libres con esa duración.")
