"""Módulo 2: pantalla Malla."""
import textwrap

import plotly.graph_objects as go
import streamlit as st

from estilo import bonito, encabezado, metricas, panel
from logica.lector_plan import leer_malla
from logica.malla import (aristas_prerrequisitos, cadena_de_cursos, cruzar_libreta,
                          cursos_que_habilita, estado_cursos, lista_prerrequisitos,
                          posiciones_red, sumar_creditos)

COLORES = {"aprobado": "#4E8F5A", "habilitado": "#2F6DB5", "bloqueado": "#9AA3B2"}
ETIQUETAS = {"aprobado": "Aprobado", "habilitado": "Puedes llevarlo", "bloqueado": "Bloqueado"}
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def etiqueta_corta(nombre):
    """'Cálculo en varias variables' -> 'Cálculo en<br>varias<br>variables' (máximo 3 líneas)."""
    lineas = textwrap.wrap(bonito(nombre), 15)
    if len(lineas) > 3:
        lineas = lineas[:3]
        lineas[2] += "…"
    return "<br>".join(lineas)


def dibujar_red(malla, estados, aprobados, resaltado=None):
    """Dibuja la malla como red: cada curso es un círculo y cada prerrequisito, una línea."""
    posiciones = posiciones_red(malla)
    nombres = dict(zip(malla["codigo"], malla["curso"]))

    # Si hay un curso resaltado: sus cursos previos y los que desbloquea
    relacionados = None
    if resaltado:
        antes, despues = cadena_de_cursos(malla, resaltado)
        relacionados = {resaltado} | antes | despues

    # Líneas: cada grupo se dibuja de una vez; None corta la línea entre un par y el siguiente
    grupos = {"resaltada": ([], [], "#C9A24D", 3.0), "aprobada": ([], [], "rgba(78,143,90,.55)", 1.6),
              "normal": ([], [], "rgba(120,130,150,.30)", 1.0), "tenue": ([], [], "rgba(120,130,150,.08)", 1.0)}
    for previo, curso in aristas_prerrequisitos(malla):
        if relacionados is None:
            clave = "aprobada" if previo in aprobados else "normal"
        else:
            clave = "resaltada" if previo in relacionados and curso in relacionados else "tenue"
        xs, ys, _, _ = grupos[clave]
        xs += [posiciones[previo][0], posiciones[curso][0], None]
        ys += [posiciones[previo][1], posiciones[curso][1], None]

    figura = go.Figure()
    for xs, ys, color, ancho in grupos.values():
        figura.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=color, width=ancho),
                                    hoverinfo="skip", showlegend=False))

    # Círculos: un grupo por estado, para que la leyenda explique los colores
    for estado, color in COLORES.items():
        cursos = malla[malla["codigo"].map(estados) == estado]
        if cursos.empty:
            continue
        figura.add_trace(go.Scatter(
            x=[posiciones[c][0] for c in cursos["codigo"]],
            y=[posiciones[c][1] for c in cursos["codigo"]],
            mode="markers+text", name=ETIQUETAS[estado],
            text=[etiqueta_corta(n) for n in cursos["curso"]],
            textposition="bottom center", textfont=dict(size=9, color="#1B2430"),
            marker=dict(
                size=[16 + 2 * c for c in cursos["creditos"]], color=color,
                symbol=["diamond" if e else "circle" for e in cursos["electivo"]],
                opacity=[1 if relacionados is None or c in relacionados else 0.25 for c in cursos["codigo"]],
                line=dict(color="white", width=1.5)),
            customdata=[[n, cr, "Sí" if e else "No"] for n, cr, e in
                        zip(cursos["curso"], cursos["creditos"], cursos["electivo"])],
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} créditos · Electivo: "
                          "%{customdata[2]}<extra></extra>"))

    # Franjas alternas para separar los semestres
    for semestre in range(1, 11):
        if semestre % 2 == 1:
            figura.add_vrect(x0=semestre - .5, x1=semestre + .5, fillcolor="#F1F4F9", line_width=0, layer="below")
    figura.update_layout(
        height=950, margin=dict(l=10, r=10, t=60, b=10), plot_bgcolor="white",
        legend=dict(orientation="h", y=1.07, x=0), dragmode=False,
        xaxis=dict(tickmode="array", tickvals=list(range(1, 11)), ticktext=ROMANOS, side="top",
                   range=[0.5, 10.5], showgrid=False, zeroline=False, fixedrange=True),
        yaxis=dict(visible=False, fixedrange=True))
    return figura


encabezado("MI VIDA ACADÉMICA", "Mi malla",
           "Mira qué cursos aprobaste, cuáles puedes llevar y cómo se conectan entre sí.")

anio = st.session_state.get("malla_anio", 2025)
malla = leer_malla(anio)
nombres = dict(zip(malla["codigo"], malla["curso"]))

aprobados = set()
libreta = st.session_state.get("libreta")
if libreta is None:
    st.info("No has subido tu libreta en «Cargar datos». Puedes simular cursos aprobados.")
else:
    aprobados, no_encontrados = cruzar_libreta(libreta, malla)
    if no_encontrados:
        st.warning(f"No se encontraron en la malla {anio}: {', '.join(no_encontrados)}")

with panel("Simular cursos aprobados", "ajustes"):
    # Streamlit borra el estado de un widget al cambiar de página: lo guardamos en otra clave
    st.session_state.setdefault(f"w_sim_{anio}", st.session_state.get(f"simulados_{anio}", []))
    simulados = st.multiselect("Marca cursos como aprobados para ver qué se desbloquea",
                               [c for c in nombres if c not in aprobados],
                               format_func=nombres.get, key=f"w_sim_{anio}")
    st.session_state[f"simulados_{anio}"] = simulados
aprobados = aprobados | set(simulados)  # unión de conjuntos
estados = estado_cursos(malla, aprobados)

# El módulo 4 (horarios) usa esta lista
st.session_state["habilitados"] = [nombres[c] for c, e in estados.items() if e == "habilitado"]

obligatorios = int(malla.loc[~malla["electivo"], "creditos"].sum())
hechos = sumar_creditos(malla, aprobados, electivo=False)
metricas([
    ("capas", "Créditos aprobados", sumar_creditos(malla, aprobados), f"Malla {anio}"),
    ("birrete", "Obligatorios que faltan", obligatorios - hechos, f"de {obligatorios} créditos"),
    ("libro", "Créditos electivos aprobados", sumar_creditos(malla, aprobados, electivo=True), "Cursos con (E)"),
])

por_nombre = {nombre: codigo for codigo, nombre in nombres.items()}  # nombre -> código
elegido = None

with panel("Mapa de la malla", "mapa"):
    vista = st.radio("Vista", ["Red", "Tarjetas"], horizontal=True, label_visibility="collapsed")
    if vista == "Red":
        st.caption("Cada círculo es un curso (rombo = electivo, más grande = más créditos). "
                   "Las líneas van del prerrequisito al curso que habilita. Pasa el mouse para ver el nombre.")
        nombre = st.selectbox("Resaltar un curso y todo lo que lo une", ["Ninguno"] + list(nombres.values()))
        elegido = por_nombre.get(nombre)
        st.plotly_chart(dibujar_red(malla, estados, aprobados, elegido))
    else:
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
        nombre = st.selectbox("Revisar un curso", list(nombres.values()))
        elegido = por_nombre[nombre]

if elegido:
    with panel(f"Detalle: {bonito(nombres[elegido])}", "libro"):
        fila = malla[malla["codigo"] == elegido].iloc[0]
        izquierda, derecha = st.columns(2)
        izquierda.write("**Prerrequisitos**")
        for codigo in sorted(lista_prerrequisitos(fila["prerrequisitos"])):
            marca = "✅" if codigo in aprobados else "❌"
            izquierda.write(f"{marca} {nombres.get(codigo, codigo)}")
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
