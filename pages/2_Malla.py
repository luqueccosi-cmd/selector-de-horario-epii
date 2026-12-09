"""Módulo 2: pantalla Malla."""
import streamlit as st

from logica.lector_plan import leer_malla
from logica.malla import (cruzar_libreta, cursos_que_habilita, estado_cursos,
                          lista_prerrequisitos, sumar_creditos)

COLORES = {"aprobado": "#4E8F5A", "habilitado": "#3E6FA8", "bloqueado": "#8A94A3"}
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
from estilo import aplicar_estilo

st.set_page_config(page_title="Malla", page_icon="🗺️", layout="wide")
aplicar_estilo()
st.title("Mi malla")

anio = st.session_state.get("malla_anio", 2025)
malla = leer_malla(anio)
nombres = dict(zip(malla["codigo"], malla["curso"]))

aprobados = set()
libreta = st.session_state.get("libreta")
if libreta is None:
    st.info("No has subido tu libreta en Inicio. Puedes simular cursos aprobados.")
else:
    aprobados, no_encontrados = cruzar_libreta(libreta, malla)
    if no_encontrados:
        st.warning(f"No se encontraron en la malla {anio}: {', '.join(no_encontrados)}")

simulados = st.multiselect("Simular: marcar como aprobados",
                           [c for c in nombres if c not in aprobados],
                           format_func=nombres.get, key=f"simulados_{anio}")
aprobados = aprobados | set(simulados)  # unión de conjuntos
estados = estado_cursos(malla, aprobados)

# El módulo 4 (horarios) usa esta lista
st.session_state["habilitados"] = [nombres[c] for c, e in estados.items() if e == "habilitado"]

obligatorios = int(malla.loc[~malla["electivo"], "creditos"].sum())
hechos = sumar_creditos(malla, aprobados, electivo=False)
uno, dos, tres = st.columns(3)
uno.metric("Créditos aprobados", sumar_creditos(malla, aprobados))
dos.metric("Obligatorios que faltan", obligatorios - hechos)
tres.metric("Créditos electivos aprobados", sumar_creditos(malla, aprobados, electivo=True))

st.markdown("🟩 Aprobado  🟦 Puedes llevarlo  ⬜ Bloqueado  ★ Electivo")

# Dos filas de 5 semestres
for inicio in (1, 6):
    for semestre, columna in zip(range(inicio, inicio + 5), st.columns(5)):
        columna.markdown(f"**Semestre {ROMANOS[semestre - 1]}**")
        for curso in malla[malla["semestre"] == semestre].itertuples():
            marca = "★ " if curso.electivo else ""
            columna.markdown(
                f"<div style='background:{COLORES[estados[curso.codigo]]};color:white;"
                f"border-radius:8px;padding:6px 8px;margin-bottom:6px;font-size:0.75rem'>"
                f"{marca}{curso.curso}<br><small>{curso.creditos} créditos</small></div>",
                unsafe_allow_html=True)

st.subheader("Revisar un curso")
elegido = st.selectbox("Curso", list(nombres), format_func=nombres.get)
fila = malla[malla["codigo"] == elegido].iloc[0]
izquierda, derecha = st.columns(2)
izquierda.write("**Prerrequisitos**")
for codigo in sorted(lista_prerrequisitos(fila["prerrequisitos"])):
    icono = "✅" if codigo in aprobados else "❌"
    izquierda.write(f"{icono} {nombres.get(codigo, codigo)}")
if not fila["prerrequisitos"]:
    izquierda.write("Ninguno")
if fila["creditos_requeridos"] > 0:
    izquierda.write(f"Además pide {fila['creditos_requeridos']} créditos aprobados.")
derecha.write("**Habilita**")
siguientes = cursos_que_habilita(malla, elegido)
for codigo in siguientes:
    derecha.write(f"➡️ {nombres[codigo]}")
if not siguientes:
    derecha.write("Ningún curso lo pide")
