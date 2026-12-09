"""Módulo 5: pantalla Horas libres del grupo."""
import pandas as pd
import plotly.express as px
import streamlit as st

from estilo import AZUL, encabezado, metricas, panel
from logica.horas_libres import (bloques_libres, cuantos_libres, libres_comunes, ocupadas_desde_excel,
                                 ocupadas_desde_horario, ocupadas_desde_tabla)
from logica.utilidades import DIAS, minutos_a_hora

encabezado("HORARIOS Y AULAS", "Horas libres del grupo",
           "Carga el horario de cada integrante y verás cuándo todos están libres.")

HORAS = [f"{h:02d}:00" for h in range(7, 21)]
opciones = ["Subir Excel del módulo Horarios", "Marcar a mano"]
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
                    archivo = st.file_uploader("Excel", type="xlsx", key=f"excel_{i}")
                    libres = ocupadas_desde_excel(archivo) if archivo else None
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
    matriz = [[conteo[(dia, m)] for dia in DIAS] for m in minutos]
    mapa = px.imshow(matriz, x=DIAS, y=[minutos_a_hora(m) for m in minutos], zmin=0, zmax=len(ocupadas),
                     color_continuous_scale=[[0, "#F4F1E8"], [1, AZUL]], aspect="auto", height=700,
                     labels={"color": "Libres"})
    mapa.update_yaxes(dtick=6)  # una etiqueta por hora
    mapa.update_xaxes(side="top")
    st.plotly_chart(mapa)
