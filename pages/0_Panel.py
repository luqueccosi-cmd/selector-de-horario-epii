"""Panel: resumen de tu avance, tu horario de hoy y los cursos que puedes llevar."""
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from estilo import barra, bonito, tarjeta
from logica.aulas import aulas_libres
from logica.lector_plan import leer_malla
from logica.libreta import calcular_promedio_ponderado
from logica.malla import cruzar_libreta, resumen_avance
from logica.utilidades import DIAS, minutos_a_hora

estado = st.session_state
# La hora se toma de Lima: en la nube el servidor usa otra zona horaria
ahora = datetime.now(ZoneInfo("America/Lima"))
saludo = "Buenos días" if ahora.hour < 12 else "Buenas tardes" if ahora.hour < 19 else "Buenas noches"
nombre = estado.get("nombre", "")

libreta = estado.get("libreta")
anio = estado.setdefault("malla_anio", 2025)
malla = leer_malla(anio)

# Cursos aprobados: los de la libreta más los que se simularon en la Malla
aprobados = set()
if libreta is not None:
    aprobados, _ = cruzar_libreta(libreta, malla)
aprobados |= set(estado.get(f"simulados_{anio}", []))
avance = resumen_avance(malla, aprobados)
habilitados = avance["habilitados"]
estado["habilitados"] = list(habilitados["curso"])  # los usa el módulo de Horarios

st.title("Panel")

# ---------- Fila 1: saludo y tres números ----------
col_saludo, col_a, col_b, col_c = st.columns([1.5, 1, 1, 1])
if libreta is None:
    texto = "Aún no cargaste tu libreta. Cárgala para ver tu promedio, tu avance y los cursos que puedes llevar."
else:
    texto = (f"Llevas {avance['creditos_aprobados']} créditos aprobados. "
             f"Puedes llevar {len(habilitados)} cursos este semestre.")
col_saludo.markdown(tarjeta("oscura", "", extra=(
    f"<div class='t-saludo'>{saludo}{', ' + nombre if nombre else ''}</div><div class='t-nota'>{texto}</div>")),
    unsafe_allow_html=True)
promedio = f"{calcular_promedio_ponderado(libreta):.2f}" if libreta is not None else "–"
col_a.markdown(tarjeta("amarillo", "Promedio ponderado", promedio, "Todas tus notas"), unsafe_allow_html=True)
col_b.markdown(tarjeta("azul", "Créditos aprobados", avance["creditos_aprobados"], f"Malla {anio}"),
               unsafe_allow_html=True)
col_c.markdown(tarjeta("lila", "Cursos que puedes llevar", len(habilitados), "Según tus prerrequisitos"),
               unsafe_allow_html=True)
if libreta is None:
    st.page_link("inicio.py", label="Cargar mi libreta", icon=":material/upload_file:")

st.write("")

# ---------- Fila 2: números pequeños, avance y hoy ----------
col_mini, col_avance, col_hoy = st.columns([1.2, 1, 1.2])
with col_mini:
    arriba, abajo = st.columns(2), st.columns(2)
    arriba[0].markdown(tarjeta("oscura", "Cursos aprobados", avance["cursos_aprobados"]), unsafe_allow_html=True)
    arriba[1].markdown(tarjeta("blanca", "Electivos (créditos)", avance["electivos_aprobados"]), unsafe_allow_html=True)
    faltan = avance["obligatorios_total"] - avance["obligatorios_hechos"]
    abajo[0].markdown(tarjeta("blanca", "Obligatorios que faltan", faltan), unsafe_allow_html=True)
    plan = estado.get("plan")
    abajo[1].markdown(tarjeta("blanca", "Cursos con horario", plan["codigo"].nunique() if plan is not None else "–"),
                      unsafe_allow_html=True)

porcentaje = 100 * avance["obligatorios_hechos"] / avance["obligatorios_total"]
col_avance.markdown(tarjeta("blanca", "Avance de la carrera", f"{porcentaje:.0f}%",
                            f"{avance['obligatorios_hechos']} de {avance['obligatorios_total']} créditos obligatorios",
                            extra=barra(porcentaje), alta=True), unsafe_allow_html=True)

# Tarjeta "Hoy": clases del horario elegido, o aulas libres ahora
hoy = DIAS[ahora.weekday()] if ahora.weekday() < 5 else None
filas = ""
if hoy is None:
    titulo, filas = "Hoy", "<div class='t-nota'>Es fin de semana: no hay clases.</div>"
elif estado.get("mi_horario"):
    titulo = f"Tus clases de hoy ({hoy})"
    clases = sorted((ini, fin, g["curso"], aula) for g in estado["mi_horario"]
                    for dia, ini, fin, aula in g["bloques"] if dia == hoy)
    filas = "".join(f"<div class='fila'><span>{minutos_a_hora(i)}–{minutos_a_hora(f)}</span>"
                    f"<span>{bonito(c)}</span></div>" for i, f, c, _ in clases) or \
            "<div class='t-nota'>No tienes clases hoy.</div>"
else:
    titulo = "Aulas libres ahora"
    filas = "<div class='t-nota'>Elige y guarda un horario en la página Horarios para ver tus clases de hoy.</div>"
    if plan is not None:
        try:
            filas = (f"<div class='t-numero'>{len(aulas_libres(plan, hoy, ahora.hour * 60 + ahora.minute // 10 * 10, 60))}"
                     "</div><div class='t-nota'>aulas libres la próxima hora</div>" + filas)
        except ValueError:
            pass  # fuera del horario de clases
col_hoy.markdown(tarjeta("oscura", titulo, extra=filas, alta=True), unsafe_allow_html=True)

st.write("")

# ---------- Fila 3: cursos que puedes llevar y accesos ----------
col_cursos, col_accesos = st.columns([2, 1])
with col_cursos.container(border=True):
    st.markdown("**Cursos que puedes llevar**")
    if habilitados.empty:
        st.caption("Cuando cargues tu libreta aparecerán aquí.")
    for curso in habilitados.head(8).itertuples():
        st.markdown(f"<div class='fila'><span>{bonito(curso.curso)}</span>"
                    f"<span class='pildora'>Sem. {curso.semestre} · {curso.creditos} cr.</span></div>",
                    unsafe_allow_html=True)
    if len(habilitados) > 8:
        st.caption(f"y {len(habilitados) - 8} más en la página Malla.")

with col_accesos.container(border=True):
    st.markdown("**Ir a**")
    st.page_link("pages/1_Mi_libreta.py", label="Mi libreta", icon=":material/description:")
    st.page_link("pages/2_Malla.py", label="Malla", icon=":material/account_tree:")
    st.page_link("pages/3_Que_nota_necesito.py", label="¿Qué nota necesito?", icon=":material/calculate:")
    st.page_link("pages/4_Horarios.py", label="Horarios", icon=":material/calendar_month:")
    st.page_link("pages/5_Horas_libres_grupo.py", label="Horas libres del grupo", icon=":material/groups:")
    st.page_link("pages/6_Aulas_libres.py", label="Aulas libres", icon=":material/meeting_room:")
    st.page_link("inicio.py", label="Cargar datos y guardar progreso", icon=":material/upload_file:")
