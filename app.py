"""Pantalla de Inicio: carga los datos que usan todos los módulos."""
from pathlib import Path

import streamlit as st

from logica.lector_libreta import leer_libreta
from logica.lector_plan import leer_malla, leer_plan
from logica.utilidades import detectar_malla
from estilo import aplicar_estilo

# Configuración de la pestaña del navegador
st.set_page_config(page_title="App académica EPII", page_icon="🎓", layout="wide")
aplicar_estilo()

st.title("App académica EPII – UNSA")

# --- Libreta ---
st.header("1. Tu libreta de notas")
st.caption("Se procesa solo en memoria: no se guarda y no se lee tu DNI.")
archivo = st.file_uploader("Sube tu libreta (PDF)", type="pdf")
if archivo:
    try:
        # session_state mantiene los datos al cambiar de página
        st.session_state["libreta"] = leer_libreta(archivo)
    except Exception as error:
        st.session_state.pop("libreta", None)
        st.error(f"No se pudo leer la libreta: {error}")

libreta = st.session_state.get("libreta")
detectada = 2025
if libreta is not None:
    detectada = detectar_malla(libreta["codigo"].iloc[0]) or 2025
    st.success(f"{len(libreta)} cursos leídos. Malla detectada: {detectada}")
    st.dataframe(libreta, hide_index=True)

# --- Malla ---
st.header("2. Tu malla")
anios = [2025, 2017]
anio = st.selectbox("Corrige la malla si no es la tuya", anios, index=anios.index(detectada))
st.session_state["malla_anio"] = anio
st.session_state["malla"] = leer_malla(anio)

# --- Plan de funcionamiento ---
st.header("3. Plan de funcionamiento")
disponibles = sorted(Path("datos/planes_funcionamiento").glob("*.xlsx"), reverse=True)
elegido = st.selectbox("Semestre", disponibles, format_func=lambda ruta: ruta.stem)
propio = st.file_uploader("O sube otro plan (Excel)", type="xlsx")
try:
    st.session_state["plan"] = leer_plan(propio or elegido)
except Exception as error:
    st.session_state.pop("plan", None)
    st.error(f"No se pudo leer el plan de funcionamiento: {error}")

# --- Resumen ---
st.header("Datos cargados")
plan = st.session_state.get("plan")
uno, dos, tres = st.columns(3)
uno.metric(f"Cursos de la malla {anio}", len(st.session_state["malla"]))
if plan is not None:
    dos.metric("Cursos con horario", plan["codigo"].nunique())
    tres.metric("Aulas conocidas", plan.loc[plan["aula"] != "SIN AULA", "aula"].nunique())
    with st.expander("Ver horarios leídos"):
        st.dataframe(plan, hide_index=True)
