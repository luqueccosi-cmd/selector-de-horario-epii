"""Inicio: resumen de tu avance, herramientas y próximas clases."""
import re
from datetime import datetime, timedelta
from html import escape
from zoneinfo import ZoneInfo

import streamlit as st

from estilo import barra, bonito, hero, icono
from logica.lector_plan import leer_malla
from logica.malla import cruzar_libreta, resumen_avance
from logica.utilidades import nombre_corto
from logica.utilidades import DIAS, minutos_a_hora

estado = st.session_state
# La hora se toma de Lima: en la nube el servidor usa otra zona horaria
ahora = datetime.now(ZoneInfo("America/Lima"))
nombre = nombre_corto(estado.get("nombre", ""))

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

porcentaje = 100 * avance["obligatorios_hechos"] / avance["obligatorios_total"]
semestre = re.search(r"(\d{4})([AB])", estado.get("plan_archivo") or "")
semestre_actual = f"{semestre.group(1)}-{semestre.group(2)}" if semestre else "–"

# ---------- Banner ----------
st.markdown(hero("PLATAFORMA ACADÉMICA", "Tu vida académica en Ingeniería Industrial",
                 "Organiza tus cursos, horarios y recursos académicos en un solo lugar."),
            unsafe_allow_html=True)

# ---------- Saludo y resumen ----------
if libreta is None:
    nota = "Carga tu libreta en «Cargar datos» para ver tu avance."
else:
    nota = "Aquí tienes un resumen de tu avance y tus herramientas académicas."
st.markdown(
    "<div class='resumen'>"
    f"<div class='saludo'><div class='hola'>¡Hola{', ' + escape(nombre) if nombre else ''}! 👋</div>"
    f"<div class='nota'>{nota}</div></div>"
    f"<div class='stat'><span class='ico'>{icono('birrete', 30)}</span><div><div class='t'>Avance de malla</div>"
    f"<div class='v'>{porcentaje:.0f} %</div>{barra(porcentaje)}</div></div>"
    f"<div class='stat'><span class='ico'>{icono('capas', 30)}</span><div><div class='t'>Créditos acumulados</div>"
    f"<div class='v'>{avance['creditos_aprobados']} <small>/ {avance['obligatorios_total']}</small></div>"
    f"{barra(100 * avance['creditos_aprobados'] / avance['obligatorios_total'])}</div></div>"
    f"<div class='semestre'><div class='t'>Semestre del plan</div><b>{escape(semestre_actual)}</b></div>"
    "</div>", unsafe_allow_html=True)

# ---------- Herramientas (cada tarjeta entera es un enlace) ----------
st.markdown("<div class='seccion'>Tus herramientas académicas</div>", unsafe_allow_html=True)
HERRAMIENTAS = [
    ("paginas/1_Mi_libreta.py", "Mi libreta", "Promedio, créditos y notas de tus cursos.", "libro"),
    ("paginas/2_Malla.py", "Malla", "Consulta el plan de estudios y tus avances.", "capas"),
    ("paginas/3_Que_nota_necesito.py", "¿Qué nota necesito?", "Calcula la nota que te falta para aprobar.", "meta"),
    ("paginas/4_Horarios.py", "Horarios", "Combinaciones de cursos sin cruces.", "calendario"),
    ("paginas/5_Horas_libres_grupo.py", "Horas libres", "Cuándo reunirte con tu grupo.", "grupo"),
    ("paginas/6_Aulas_libres.py", "Aulas libres", "Dónde estudiar ahora.", "puerta"),
]
for fila in range(0, 6, 3):
    for columna, (ruta, titulo, descripcion, ico) in zip(st.columns(3), HERRAMIENTAS[fila:fila + 3]):
        with columna.container(key=f"herr_{titulo}"):
            st.markdown(f"<div class='herr'><div class='caja'>{icono(ico, 24)}</div><div>"
                        f"<div class='nombre'>{titulo}</div><div class='desc'>{descripcion}</div></div>"
                        "<div class='flecha'>›</div></div>", unsafe_allow_html=True)
            st.page_link(ruta, label=titulo)  # invisible: cubre toda la tarjeta

st.write("")

# ---------- Abajo: próximas clases y avance ----------
izquierda, derecha = st.columns([1.5, 1])

# Próximas clases: se ordenan por cuántos días faltan desde hoy
clases = []
for grupo in estado.get("mi_horario") or []:
    for dia, inicio, fin, aula in grupo["bloques"]:
        faltan = (DIAS.index(dia) - ahora.weekday()) % 7
        if faltan == 0 and fin <= ahora.hour * 60 + ahora.minute:
            faltan = 7  # ya pasó hoy: la próxima es en una semana
        clases.append((faltan, inicio, fin, grupo["curso"], aula))
clases.sort()

with izquierda.container(key="proximas"):
    filas = ""
    for faltan, inicio, fin, curso, aula in clases[:4]:
        fecha = ahora + timedelta(days=faltan)
        filas += (f"<div class='clase'><div class='dia'><small>{DIAS[fecha.weekday()][:3]}</small>"
                  f"<b>{fecha.day}</b></div><div><div class='tit'>{escape(bonito(curso))}</div>"
                  f"<div class='det'>{escape(aula)} · {minutos_a_hora(inicio)}–{minutos_a_hora(fin)}</div></div>"
                  "<span class='pildora'>Clase</span></div>")
    if not filas:
        filas = ("<div class='vacio'>Aún no elegiste un horario. Genera uno en «Horarios» y pulsa "
                 "«Guardar como mi horario del semestre» para ver aquí tus próximas clases.</div>")
    st.markdown(f"<div class='panel'><div class='cab'>{icono('calendario', 22)}Próximas clases</div>"
                f"<div class='cuerpo'>{filas}</div></div>", unsafe_allow_html=True)
    st.page_link("paginas/4_Horarios.py", label="Ver horarios →")

with derecha:
    st.markdown(
        f"<div class='panel clara'><div class='cab'>{icono('barras', 22)}Tu avance académico</div>"
        f"<div class='avance'><div class='dona' style='--p:{porcentaje:.0f}'><div><b>{porcentaje:.0f} %</b>"
        "<span>de la malla</span></div></div><div class='datos'>"
        f"<div class='f'>{icono('check', 18)}Cursos aprobados<b>{avance['cursos_aprobados']}</b></div>"
        f"<div class='f'>{icono('libro', 18)}Puedes llevar<b>{len(habilitados)}</b></div>"
        f"<div class='f'>{icono('birrete', 18)}Créditos<b>{avance['creditos_aprobados']} / "
        f"{avance['obligatorios_total']}</b></div></div></div></div>", unsafe_allow_html=True)
