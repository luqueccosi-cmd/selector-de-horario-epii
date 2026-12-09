"""Módulo 2: pantalla Malla."""
import matplotlib.pyplot as plt
import streamlit as st

from estilo import bonito, encabezado, metricas, panel
from graficos import red_de_malla
from logica.lector_plan import leer_malla
from logica.malla import (aristas_prerrequisitos, cadena_de_cursos, cruzar_libreta,
                          cursos_que_habilita, estado_cursos, lista_prerrequisitos,
                          posiciones_red, sumar_creditos)

COLORES = {"aprobado": "#4E8F5A", "habilitado": "#2F6DB5", "bloqueado": "#9AA3B2"}
ETIQUETAS = {"aprobado": "Aprobado", "habilitado": "Puedes llevarlo", "bloqueado": "Bloqueado"}
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def dibujar_red(malla, estados, aprobados, resaltado=None):
    """Prepara los datos de la red y le pide la figura a graficos.py."""
    relacionados = None
    if resaltado:  # sus cursos previos y los que desbloquea
        antes, despues = cadena_de_cursos(malla, resaltado)
        relacionados = {resaltado} | antes | despues
    return red_de_malla(malla, posiciones_red(malla), aristas_prerrequisitos(malla), estados, aprobados,
                        COLORES, ETIQUETAS, resaltado, relacionados)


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
        figura = dibujar_red(malla, estados, aprobados, elegido)
        st.pyplot(figura)
        plt.close(figura)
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
