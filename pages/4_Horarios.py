"""Módulo 4: pantalla Generador de horarios."""
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from logica.horarios import (LIMITE_COMBINACIONES, armar_grupos, contar_combinaciones,
                             exportar_excel, generar_horarios, horario_a_tabla, minutos_libres)
from logica.utilidades import DIAS, hora_a_minutos, normalizar
from estilo import aplicar_estilo

st.set_page_config(page_title="Horarios", page_icon="🗓️", layout="wide")
aplicar_estilo()
st.title("Generador de horarios")

plan = st.session_state.get("plan")
if plan is None:
    st.warning("Primero carga el plan de funcionamiento en Inicio.")
    st.stop()

# Solo los cursos de tu malla
anio = st.session_state.get("malla_anio", 2025)
plan = plan[plan["plan"] == anio]
nombres = dict(zip(plan["curso"].map(normalizar), plan["curso"]))  # normalizado -> nombre

# --- 1. Cursos ---
st.header("1. Elige tus cursos")
habilitados = {normalizar(c) for c in st.session_state.get("habilitados", [])}
solo_habilitados = False
if habilitados:
    solo_habilitados = st.checkbox("Mostrar solo los cursos que puedo llevar (según la Malla)", True)
opciones = sorted(nombres[n] for n in nombres if not solo_habilitados or n in habilitados)
elegidos = st.multiselect("Cursos", opciones)
cursos = [normalizar(nombre) for nombre in elegidos]  # de vuelta al nombre normalizado

# --- 2. Docentes ---
docentes = {}
if cursos:
    st.header("2. ¿Con qué docente?")
    columnas = st.columns(3)
    for i, curso in enumerate(cursos):
        lista = sorted(plan.loc[plan["curso"].map(normalizar) == curso, "docente"].unique())
        docentes[curso] = columnas[i % 3].selectbox(nombres[curso], ["Cualquiera"] + lista, key=f"doc_{curso}")

# --- 3. Preferencias ---
st.header("3. Preferencias")
uno, dos = st.columns(2)
dia_libre = uno.selectbox("Quiero un día libre", ["Ninguno"] + DIAS)
hora = dos.selectbox("No quiero clases después de", ["Sin límite"] + [f"{h}:00" for h in range(12, 22)])

# --- 4. Generar ---
if st.button("Generar horarios", type="primary", disabled=not cursos):
    lista_grupos = [armar_grupos(plan, c, None if docentes[c] == "Cualquiera" else docentes[c])
                    for c in cursos]
    vacios = [nombres[c] for c, g in zip(cursos, lista_grupos) if not g]
    total = contar_combinaciones(lista_grupos)
    if vacios:
        st.error(f"No hay grupos para: {', '.join(vacios)}. Cambia el docente o quita el curso.")
    elif total > LIMITE_COMBINACIONES:
        st.error(f"Hay {total:,} combinaciones (el máximo es {LIMITE_COMBINACIONES:,}). "
                 "Fija docentes o quita cursos.")
    else:
        with st.spinner("Probando combinaciones..."):
            probadas, validas, mejores = generar_horarios(
                lista_grupos,
                None if dia_libre == "Ninguno" else dia_libre,
                None if hora == "Sin límite" else hora_a_minutos(hora))
        st.session_state["resultado"] = (probadas, validas, mejores)
        st.session_state["indice"] = 0

resultado = st.session_state.get("resultado")
if resultado:
    probadas, validas, mejores = resultado
    uno, dos = st.columns(2)
    uno.metric("Combinaciones probadas", f"{probadas:,}")
    dos.metric("Horarios sin cruces", f"{validas:,}")
    if not mejores:
        st.warning("Ningún horario cumple. Prueba con otro docente o sin las preferencias.")
        st.stop()

    anterior, centro, siguiente = st.columns([1, 3, 1])
    if anterior.button("⬅️ Anterior"):
        st.session_state["indice"] = max(0, st.session_state["indice"] - 1)
    if siguiente.button("Siguiente ➡️"):
        st.session_state["indice"] = min(len(mejores) - 1, st.session_state["indice"] + 1)
    indice = st.session_state["indice"]
    horario = mejores[indice]
    centro.subheader(f"Opción {indice + 1} de {len(mejores)} · "
                     f"{minutos_libres(horario) / 60:.1f} h libres entre clases")

    tabla = pd.DataFrame(horario_a_tabla(horario))
    # px.timeline necesita fechas: usamos un día cualquiera y solo mostramos la hora
    tabla["desde"] = tabla["inicio"].map(lambda h: datetime.strptime(f"2000-01-01 {h}", "%Y-%m-%d %H:%M"))
    tabla["hasta"] = tabla["fin"].map(lambda h: datetime.strptime(f"2000-01-01 {h}", "%Y-%m-%d %H:%M"))
    grafica = px.timeline(tabla, x_start="desde", x_end="hasta", y="dia", color="curso",
                          text="grupo", hover_data=["docente", "aula"],
                          category_orders={"dia": DIAS})
    grafica.update_yaxes(autorange="reversed", title="")
    grafica.update_xaxes(tickformat="%H:%M", title="")
    st.plotly_chart(grafica)
    st.dataframe(tabla[["curso", "grupo", "docente", "dia", "inicio", "fin", "aula"]], hide_index=True)

    izquierda, derecha = st.columns(2)
    if izquierda.button("✅ Usar este horario (para Horas libres del grupo)"):
        st.session_state["mi_horario"] = horario
        st.success("Horario guardado.")
    derecha.download_button("📥 Descargar en Excel", exportar_excel(horario), "mi_horario.xlsx")
