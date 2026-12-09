"""Pantalla de Inicio: carga los datos que usan todos los módulos."""
from pathlib import Path

import streamlit as st

from logica.lector_libreta import leer_libreta
from logica.lector_plan import leer_malla, leer_plan
from logica.utilidades import detectar_malla

st.markdown(
    "<div class='hero'><h1>Tu vida académica, en un solo lugar</h1>"
    "<p>Libreta, malla, horarios y aulas de Ingeniería Industrial – UNSA.</p></div>",
    unsafe_allow_html=True)

# Accesos directos a los módulos
MODULOS = [
    ("pages/1_Mi_libreta.py", "Mi libreta", ":material/description:", "Promedio, créditos y notas."),
    ("pages/2_Malla.py", "Malla", ":material/account_tree:", "Qué cursos puedes llevar."),
    ("pages/3_Que_nota_necesito.py", "¿Qué nota necesito?", ":material/calculate:", "La nota que falta para aprobar."),
    ("pages/4_Horarios.py", "Horarios", ":material/calendar_month:", "Combinaciones sin cruces."),
    ("pages/5_Horas_libres_grupo.py", "Horas libres", ":material/groups:", "Cuándo reunirte con tu grupo."),
    ("pages/6_Aulas_libres.py", "Aulas libres", ":material/meeting_room:", "Dónde estudiar ahora."),
]
for fila in range(0, 6, 3):
    for columna, (ruta, nombre, icono, descripcion) in zip(st.columns(3), MODULOS[fila:fila + 3]):
        with columna.container(border=True):
            st.markdown(f"**{nombre}**")
            st.caption(descripcion)
            st.page_link(ruta, label="Abrir", icon=icono)

st.divider()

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
