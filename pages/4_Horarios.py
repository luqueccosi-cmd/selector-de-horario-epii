"""Módulo 4: pantalla Generador de horarios."""
import pandas as pd
import streamlit as st

from estilo import encabezado, metricas, mostrar_horario, panel
from logica.lector_plan import leer_malla
from logica.libreta import semestre_que_toca
from logica.malla import cruzar_libreta, estado_cursos
from logica.horarios import (LIMITE_COMBINACIONES, armar_grupos, contar_combinaciones,
                             exportar_excel, generar_horarios, horario_a_tabla, minutos_libres)
from logica.utilidades import DIAS, hora_a_minutos, normalizar

encabezado("HORARIOS Y AULAS", "Generador de horarios",
           "Elige tus cursos y te mostramos las mejores combinaciones sin cruces.")

plan = st.session_state.get("plan")
if plan is None:
    with panel("Falta el plan de funcionamiento", "calendario"):
        st.write("Carga el plan de funcionamiento en **Cargar datos** para generar horarios.")
        st.page_link("inicio.py", label="Ir a Cargar datos", icon=":material/upload_file:")
    st.stop()

# Solo los cursos de tu malla
anio = st.session_state.get("malla_anio", 2025)
plan = plan[plan["plan"] == anio]

# Con la libreta se calcula aquí mismo qué puedes llevar (no hace falta abrir antes la Malla)
libreta = st.session_state.get("libreta")
habilitados = st.session_state.get("habilitados", [])
semestre = 10
if libreta is not None:
    malla = leer_malla(anio)
    aprobados = cruzar_libreta(libreta, malla)[0] | set(st.session_state.get(f"simulados_{anio}", []))
    estados = estado_cursos(malla, aprobados)
    habilitados = [c.curso for c in malla.itertuples() if estados[c.codigo] == "habilitado"]
    semestre = semestre_que_toca(libreta)
nombres = dict(zip(plan["curso"].map(normalizar), plan["curso"]))  # normalizado -> nombre

# --- 1. Cursos ---
with panel("1. Elige tus cursos", "libro"):
    semestre = st.selectbox("Estoy en el semestre", list(range(1, 11)), index=semestre - 1,
                            help="Se muestran los cursos de este semestre y los que debas de semestres anteriores.")
    nombres_semestre = set(plan.loc[plan["semestre"] <= semestre, "curso"].map(normalizar))
    habilitados = {normalizar(c) for c in habilitados}
    solo_habilitados = False
    if habilitados:
        solo_habilitados = st.checkbox("Mostrar solo los cursos que puedo llevar (según la Malla)", True)
    opciones = sorted(nombres[n] for n in nombres_semestre
                      if not solo_habilitados or n in habilitados)
    elegidos = st.multiselect("Cursos", opciones)
    cursos = [normalizar(nombre) for nombre in elegidos]  # de vuelta al nombre normalizado

# --- 2. Docentes ---
docentes = {}
with panel("2. ¿Con qué docente?", "grupo"):
    if not cursos:
        st.caption("Elige al menos un curso para escoger el docente de cada uno.")
    else:
        columnas = st.columns(3)
        for i, curso in enumerate(cursos):
            lista = sorted(plan.loc[plan["curso"].map(normalizar) == curso, "docente"].unique())
            docentes[curso] = columnas[i % 3].selectbox(nombres[curso], ["Cualquiera"] + lista,
                                                        key=f"doc_{curso}")

# --- 3. Preferencias ---
with panel("3. Preferencias", "ajustes"):
    uno, dos = st.columns(2)
    dia_libre = uno.selectbox("Quiero un día libre", ["Ninguno"] + DIAS)
    hora = dos.selectbox("No quiero clases después de", ["Sin límite"] + [f"{h}:00" for h in range(12, 22)])

# --- Generar ---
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
    metricas([("calculadora", "Combinaciones probadas", f"{probadas:,}", "todas las posibles"),
              ("check", "Horarios sin cruces", f"{validas:,}", "que cumplen tus preferencias")])
    if not mejores:
        st.warning("Ningún horario cumple. Prueba con otro docente o sin las preferencias.")
        st.stop()

    with panel("Tus mejores horarios", "calendario"):
        anterior, centro, siguiente = st.columns([1, 3, 1])
        if anterior.button("← Anterior"):
            st.session_state["indice"] = max(0, st.session_state["indice"] - 1)
        if siguiente.button("Siguiente →"):
            st.session_state["indice"] = min(len(mejores) - 1, st.session_state["indice"] + 1)
        indice = st.session_state["indice"]
        horario = mejores[indice]
        centro.markdown(f"**Opción {indice + 1} de {len(mejores)}** · "
                        f"{minutos_libres(horario) / 60:.1f} h libres entre clases")

        tabla = pd.DataFrame(horario_a_tabla(horario))
        mostrar_horario(horario)
        for grupo in horario:
            if grupo.get("faltan_lab"):
                st.warning(f"**{grupo['curso']}** (grupo {grupo['grupo']}): faltan "
                           f"{grupo['faltan_lab']} horas de laboratorio. El plan no dice qué día ni a qué hora.",
                           icon=":material/science:")
        st.dataframe(tabla[["curso", "grupo", "docente", "dia", "inicio", "fin", "aula"]], hide_index=True)

        izquierda, derecha = st.columns(2)
        if izquierda.button("Usar este horario (para el Inicio y Horas libres)", icon=":material/check:"):
            st.session_state["mi_horario"] = horario
            st.success("Horario guardado.")
        with derecha.popover("Descargar en Excel", icon=":material/download:"):
            st.caption("Opcionales: salen en la cabecera del archivo, igual que en tu matrícula. No se guardan.")
            cui = st.text_input("C.U.I.", key="w_cui")
            dni = st.text_input("DNI", key="w_dni")
            st.download_button("Descargar", exportar_excel(horario, st.session_state.get("nombre", ""), cui, dni),
                               "mi_horario.xlsx", icon=":material/download:", type="primary")
