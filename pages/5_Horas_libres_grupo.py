"""Módulo 5: pantalla Horas libres del grupo."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from estilo import encabezado, metricas, panel
from graficos import mapa_de_calor
from logica.horas_libres import (bloques_libres, cuantos_libres, libres_comunes, ocupadas_desde_excel, ocupadas_desde_pdf,
                                 ocupadas_desde_horario, ocupadas_desde_tabla)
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

with panel("Cuándo están todos libres", "calendario"):
    minimo = st.slider("Duración mínima del bloque (minutos)", 30, 240, 60, step=30)
    bloques = bloques_libres(libres_comunes(ocupadas), minimo)
    if bloques:
        metricas([("grupo", "Integrantes", len(ocupadas), "con horario cargado"),
                  ("calendario", "Bloques libres en común", len(bloques), f"de al menos {minimo} min")])
        st.dataframe(pd.DataFrame(bloques, columns=["día", "desde", "hasta", "minutos"]), hide_index=True)
    else:
        st.warning("No hay ningún bloque en que todos estén libres con esa duración.")

with panel("Mapa de calor: cuántos están libres en cada franja", "mapa"):
    conteo = cuantos_libres(ocupadas)
    minutos = sorted({m for _, m in conteo})
    matriz = np.array([[conteo[(dia, m)] for dia in DIAS] for m in minutos])  # una fila por franja
    figura = mapa_de_calor(matriz, minutos, len(ocupadas))
    st.pyplot(figura)
    plt.close(figura)
