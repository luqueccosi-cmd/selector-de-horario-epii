"""Estilo común: se llama una vez desde app.py y vale para todas las páginas."""
from contextlib import contextmanager
from html import escape

import streamlit as st

from logica.horarios import grilla_horario

GUINDA = "#650A1B"
GUINDA_OSCURO = "#45050F"
DORADO = "#C9A24D"
TEXTO = "#2E1A1E"
PALETA = [GUINDA, DORADO, "#B0485C", "#8C6A4F", "#D98C9A", "#7A4E6D", "#E3C478", "#B0A2A5"]
SERIF = "Georgia, 'Times New Roman', serif"

# Iconos de línea (24x24). Cada uno es el contenido de un <svg>.
ICONOS = {
    "libro": "<path d='M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z'/><path d='M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z'/>",
    "capas": "<path d='m12.8 2.2a2 2 0 0 0-1.6 0L2.6 6.1a1 1 0 0 0 0 1.8l8.6 3.9a2 2 0 0 0 1.6 0l8.6-3.9a1 1 0 0 0 0-1.8z'/>"
             "<path d='M2 12a1 1 0 0 0 .6.9l8.6 3.9a2 2 0 0 0 1.6 0l8.6-3.9A1 1 0 0 0 22 12'/>"
             "<path d='M2 17a1 1 0 0 0 .6.9l8.6 3.9a2 2 0 0 0 1.6 0l8.6-3.9A1 1 0 0 0 22 17'/>",
    "meta": "<circle cx='12' cy='12' r='10'/><circle cx='12' cy='12' r='6'/><circle cx='12' cy='12' r='2'/>",
    "calendario": "<rect x='3' y='4' width='18' height='18' rx='2'/><path d='M16 2v4M8 2v4M3 10h18'/>",
    "grupo": "<path d='M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2'/><circle cx='9' cy='7' r='4'/>"
             "<path d='M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8'/>",
    "puerta": "<path d='M13 4h3a2 2 0 0 1 2 2v14M2 20h3M13 20h9M10 12v.01'/>"
              "<path d='M13 4.6v16.1a1 1 0 0 1-1.2 1L5 20V5.6a2 2 0 0 1 1.5-1.9l4-1A2 2 0 0 1 13 4.6z'/>",
    "birrete": "<path d='M21.4 10.9a1 1 0 0 0 0-1.8L12.8 5.2a2 2 0 0 0-1.6 0L2.6 9.1a1 1 0 0 0 0 1.8l8.6 3.9a2 2 0 0 0 1.6 0z'/>"
               "<path d='M22 10v6M6 12.5V16a6 3 0 0 0 12 0v-3.5'/>",
    "barras": "<path d='M12 20V10M18 20V4M6 20v-4'/>",
    "check": "<path d='M20 6 9 17l-5-5'/>",
    "calculadora": "<rect x='4' y='2' width='16' height='20' rx='2'/><path d='M8 6h8M8 11h.01M12 11h.01M16 11h.01M8 15h.01M12 15h.01M16 15h.01M8 19h.01M12 19h.01M16 19h.01'/>",
    "lista": "<path d='M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01'/>",
    "ajustes": "<path d='M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6'/>",
    "subir": "<path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12'/>",
    "bajar": "<path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3'/>",
    "mapa": "<path d='M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z'/><path d='M9 3v15M15 6v15'/>",
}


def icono(nombre, tamano=22, color="currentColor"):
    """Devuelve el HTML de un icono de línea."""
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{tamano}' height='{tamano}' viewBox='0 0 24 24' "
            f"fill='none' stroke='{color}' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>"
            f"{ICONOS[nombre]}</svg>")


CSS = f"""
<style>
/* ---------- Base ---------- */
.block-container {{ padding-top: 4.5rem; max-width: 1180px; }}
h1, h2, h3, [data-testid="stHeading"] * {{ font-family: {SERIF} !important; color: {GUINDA}; }}
h1 {{ font-weight: 700; }}

[data-testid="stMetric"] {{ background: white; border: 1px solid #EBE0E1; border-radius: 14px;
    padding: 14px 18px; box-shadow: 0 2px 10px rgba(101,10,27,.05); }}
[data-testid="stMetricLabel"] {{ color: #7D6E72; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: white; border-radius: 14px;
    border-color: #EBE0E1; box-shadow: 0 2px 10px rgba(101,10,27,.05); }}

/* ---------- Banner ---------- */
.hero {{ position: relative; overflow: hidden; border-radius: 16px; padding: 34px 40px; min-height: 170px;
    background: linear-gradient(100deg, {GUINDA_OSCURO} 0%, #7A1426 62%, #99293F 100%);
    box-shadow: 0 10px 26px rgba(69,5,15,.22); }}
.hero .kicker {{ color: #EBCFD4; font-size: .7rem; letter-spacing: .22em; display: flex; align-items: center; gap: 12px; }}
.hero .kicker i {{ display: inline-block; width: 38px; height: 2px; background: {DORADO}; }}
.hero .titulo {{ font-family: {SERIF}; color: white; font-size: 2.1rem; line-height: 1.2; margin: .6rem 0 .5rem 0; max-width: 62%; }}
.hero .sub {{ color: #F1DCE0; max-width: 55%; }}
.hero svg {{ position: absolute; right: 0; top: 0; height: 100%; width: 46%; }}

/* ---------- Encabezado compacto de las páginas ---------- */
.hero.chico {{ padding: 24px 34px; min-height: 0; margin-bottom: 1.2rem; }}
.hero.chico .titulo {{ font-size: 1.8rem; margin: .4rem 0 .3rem 0; max-width: 70%; }}
.hero.chico .sub {{ max-width: 65%; font-size: .95rem; }}

/* ---------- Tarjetas de números ---------- */
.metricas {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; margin: .2rem 0 1rem 0; }}
.met {{ background: white; border: 1px solid #EBE0E1; border-radius: 14px; padding: 16px 18px;
    display: flex; align-items: center; gap: 14px; box-shadow: 0 2px 10px rgba(101,10,27,.05); }}
.met .ico {{ width: 46px; height: 46px; border-radius: 12px; background: #F6E9EB; color: {GUINDA};
    display: flex; align-items: center; justify-content: center; flex: none; }}
.met .t {{ font-size: .78rem; color: #6F6064; }}
.met .v {{ font-family: {SERIF}; font-size: 1.75rem; font-weight: 700; color: {GUINDA}; line-height: 1.15; }}
.met .n {{ font-size: .75rem; color: #98898D; }}

/* ---------- Paneles con cabecera guinda ---------- */
.cab-panel {{ margin: -1rem -1rem .6rem -1rem; background: {GUINDA}; color: white; padding: 12px 18px;
    border-radius: 13px 13px 0 0; display: flex; align-items: center; gap: 10px;
    font-family: {SERIF}; font-size: 1.02rem; font-weight: 700; }}
.cab-panel svg {{ color: {DORADO}; }}

/* ---------- Resultado destacado ---------- */
.resultado {{ border-radius: 14px; padding: 22px 24px; text-align: center; border: 1px solid transparent; }}
.resultado .etq {{ font-size: .8rem; color: #6F6064; }}
.resultado .num {{ font-family: {SERIF}; font-size: 3.4rem; font-weight: 700; color: {GUINDA}; line-height: 1.1; }}
.resultado .msg {{ font-size: .95rem; color: {TEXTO}; margin-top: .3rem; }}
.resultado.ok {{ background: #EAF6EE; border-color: #CBE6D4; }}
.resultado.alerta {{ background: #FFF6DE; border-color: #EFDDA9; }}
.resultado.malo {{ background: #FDECEC; border-color: #F2C9C9; }}

/* ---------- Controles ---------- */
[data-baseweb="select"] > div, [data-baseweb="input"], [data-testid="stNumberInput"] input {{ border-radius: 10px; }}
.stButton > button, .stDownloadButton > button {{ border-radius: 10px; font-weight: 600; }}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{ background: {GUINDA}; border-color: {GUINDA}; color: white; }}

/* ---------- Fila de resumen ---------- */
.resumen {{ display: flex; align-items: center; gap: 0; margin: 1.2rem 0 .4rem 0; }}
.resumen .saludo {{ flex: 1.6; padding-right: 20px; }}
.resumen .saludo .hola {{ font-family: {SERIF}; font-size: 1.6rem; font-weight: 700; color: {GUINDA}; }}
.resumen .saludo .nota {{ color: #6F6064; font-size: .92rem; }}
.stat {{ flex: 1; display: flex; align-items: center; gap: 12px; padding: 0 22px; border-left: 1px solid #E6DADB; }}
.stat .ico {{ color: {DORADO}; }}
.stat .t {{ font-size: .75rem; color: #6F6064; }}
.stat .v {{ font-size: 1.3rem; font-weight: 700; color: {GUINDA}; }}
.stat .v small {{ font-size: .9rem; font-weight: 500; color: #6F6064; }}
.barra {{ height: 7px; border-radius: 99px; background: #EEE3E4; overflow: hidden; margin-top: 4px; min-width: 130px; }}
.barra div {{ height: 100%; background: {GUINDA}; border-radius: 99px; }}
.semestre {{ flex: .8; margin-left: 22px; background: #FBF3E0; border: 1px solid #EBDDB8; border-radius: 12px;
    padding: 8px 14px; text-align: center; }}
.semestre .t {{ font-size: .72rem; color: #6B5A2A; }}
.semestre b {{ font-family: {SERIF}; font-size: 1.1rem; color: {GUINDA}; }}

/* ---------- Tarjetas de herramientas (clicables) ---------- */
.seccion {{ font-family: {SERIF}; font-size: 1.5rem; font-weight: 700; color: {GUINDA}; margin: 1.2rem 0 .8rem 0; }}
[class*="st-key-herr_"] {{ position: relative; background: white; border: 1px solid #EBE0E1; border-radius: 14px;
    box-shadow: 0 2px 10px rgba(101,10,27,.05); transition: box-shadow .15s, transform .15s; }}
[class*="st-key-herr_"]:hover {{ box-shadow: 0 8px 20px rgba(101,10,27,.13); transform: translateY(-2px); }}
[class*="st-key-herr_"] div {{ position: static !important; }}  /* así el enlace se estira sobre la tarjeta */
[class*="st-key-herr_"] a {{ position: absolute; inset: 0; opacity: 0; z-index: 5; }}
.herr {{ display: flex; align-items: center; gap: 14px; padding: 16px 18px; }}
.herr .caja {{ width: 46px; height: 46px; border-radius: 12px; background: #F6E9EB; color: {GUINDA};
    display: flex; align-items: center; justify-content: center; flex: none; }}
.herr .nombre {{ font-family: {SERIF}; font-size: 1.1rem; font-weight: 700; color: {GUINDA}; }}
.herr .desc {{ font-size: .8rem; color: #6F6064; }}
.herr .flecha {{ margin-left: auto; color: {DORADO}; font-size: 1.4rem; }}

/* ---------- Tarjetas inferiores ---------- */
.panel {{ background: white; border: 1px solid #EBE0E1; border-radius: 14px; overflow: hidden;
    box-shadow: 0 2px 10px rgba(101,10,27,.05); height: 100%; }}
.panel .cab {{ background: {GUINDA}; color: white; padding: 13px 18px; display: flex; align-items: center; gap: 10px;
    font-family: {SERIF}; font-size: 1.05rem; font-weight: 700; }}
.panel .cab svg {{ color: {DORADO}; }}
.panel.clara .cab {{ background: white; color: {GUINDA}; border-bottom: 2px solid #EBDDB8; }}
.panel .cuerpo {{ padding: 6px 18px 14px 18px; }}
.clase {{ display: flex; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid #F0E7E8; }}
.clase:last-child {{ border-bottom: 0; }}
.clase .dia {{ background: #F6EFEF; border-radius: 10px; width: 46px; padding: 4px 0; text-align: center; flex: none; }}
.clase .dia small {{ display: block; font-size: .65rem; color: #7D6E72; }}
.clase .dia b {{ font-size: 1.05rem; color: {GUINDA}; }}
.clase .tit {{ font-weight: 600; font-size: .9rem; color: {TEXTO}; }}
.clase .det {{ font-size: .78rem; color: #7D6E72; }}
.pildora {{ margin-left: auto; background: #FBF3E0; color: #7A6320; border-radius: 99px; padding: 2px 12px;
    font-size: .72rem; font-weight: 600; white-space: nowrap; }}
.vacio {{ color: #7D6E72; font-size: .9rem; padding: 14px 0; }}
.avance {{ display: flex; align-items: center; gap: 22px; padding: 18px; }}
.dona {{ position: relative; width: 140px; height: 140px; border-radius: 50%; flex: none;
    background: conic-gradient({GUINDA} calc(var(--p) * 1%), #EEE3E4 0); }}
.dona div {{ position: absolute; inset: 15px; background: white; border-radius: 50%; display: flex;
    flex-direction: column; align-items: center; justify-content: center; }}
.dona b {{ font-family: {SERIF}; font-size: 1.7rem; color: {GUINDA}; }}
.dona span {{ font-size: .7rem; color: #7D6E72; }}
.datos {{ flex: 1; border-left: 1px solid #E6DADB; padding-left: 18px; }}
.datos .f {{ display: flex; align-items: center; gap: 10px; padding: 9px 0; font-size: .88rem; color: {TEXTO}; }}
.datos .f svg {{ color: {DORADO}; }}
.datos .f b {{ margin-left: auto; color: {GUINDA}; }}
.st-key-proximas {{ position: relative; }}
.st-key-proximas div {{ position: static !important; }}
.st-key-proximas a {{ position: absolute; top: 12px; right: 18px; width: auto !important; z-index: 5; color: {DORADO} !important; font-size: .85rem; }}
.st-key-proximas a * {{ color: #E3C478 !important; }}

/* ---------- Menú lateral claro ---------- */
[data-testid="stSidebarHeader"] {{ height: auto; padding: 1.2rem 1rem .4rem 1rem; }}
[data-testid="stSidebarHeader"] img, img[data-testid="stLogo"] {{ height: 3.4rem !important; max-width: none !important; }}
[data-testid="stSidebar"] {{ background: #FDFBFB; border-right: 1px solid #F0E7E8; }}
[data-testid="stSidebar"] * {{ color: {TEXTO}; }}
[data-testid="stSidebarNav"] span[data-testid="stNavSectionHeader"], [data-testid="stSidebarNav"] header {{
    color: #98898D !important; text-transform: uppercase; font-size: .68rem; letter-spacing: .1em; margin-top: .9rem; }}
[data-testid="stSidebarNav"] a {{ border-radius: 12px; padding: .55rem .8rem; margin: 2px 0; transition: background .15s; }}
[data-testid="stSidebarNav"] a:hover {{ background: #F3EBEC; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: {GUINDA}; box-shadow: 0 4px 10px rgba(101,10,27,.25); }}
[data-testid="stSidebarNav"] a[aria-current="page"] * {{ color: white !important; font-weight: 600; }}
.tarjeta-datos {{ background: white; border: 1px solid #EBE0E1; border-radius: 14px; padding: 12px 14px;
    margin-top: 1rem; font-size: .85rem; line-height: 1.8; }}
.tarjeta-datos b {{ display: block; color: {GUINDA}; margin-bottom: .1rem; }}
.tarjeta-datos .si {{ color: #3E8E5A; }}
.tarjeta-datos .no {{ color: #B0A2A5; }}
.pie-sidebar {{ position: fixed; bottom: 0; left: 0; width: 244px; text-align: center; padding-bottom: 14px;
    pointer-events: none; }}
.pie-sidebar span {{ font-family: {SERIF}; letter-spacing: .3em; font-size: .8rem; color: #B49A5B; }}
/* ---------- Pantallas bajas: el dibujo del pie taparía el menú ---------- */
@media (max-height: 800px) {{ .pie-sidebar {{ display: none; }} }}

/* ---------- Pantallas chicas (celular) ---------- */
@media (max-width: 700px) {{
  .hero, .hero.chico {{ padding: 20px 18px; min-height: 0; }}
  .hero .titulo, .hero.chico .titulo {{ font-size: 1.45rem; max-width: 100%; }}
  .hero .sub, .hero.chico .sub {{ max-width: 100%; font-size: .9rem; }}
  .hero svg {{ opacity: .35; width: 80%; }}
  .resumen {{ flex-wrap: wrap; gap: 12px 0; }}
  .resumen .saludo {{ flex: 1 1 100%; padding-right: 0; }}
  .stat {{ flex: 1 1 50%; padding: 0 10px 0 0; border-left: none; }}
  .barra {{ min-width: 70px; }}
  .semestre {{ flex: 1 1 100%; margin-left: 0; }}
  .resultado .num {{ font-size: 2.6rem; }}
  .block-container {{ padding-left: 1rem !important; padding-right: 1rem !important; }}
}}
</style>
"""

# Dibujo propio (volcán y edificio) para el banner y el pie del menú
DIBUJO_BANNER = (
    "<svg viewBox='0 0 400 200' preserveAspectRatio='xMaxYMid slice' xmlns='http://www.w3.org/2000/svg'>"
    "<path d='M180 0 Q330 20 400 150' fill='none' stroke='#C9A24D' stroke-width='2.5' opacity='.9'/>"
    "<path d='M205 0 Q345 30 400 120' fill='none' stroke='#C9A24D' stroke-width='1' opacity='.5'/>"
    "<g fill='rgba(255,255,255,.10)'><rect x='225' y='88' width='175' height='112'/>"
    "<rect x='255' y='62' width='145' height='26'/></g>"
    "<g stroke='rgba(255,255,255,.28)' stroke-width='1.5'>"
    + "".join(f"<line x1='{x}' y1='92' x2='{x}' y2='200'/>" for x in range(240, 400, 20))
    + "<line x1='225' y1='120' x2='400' y2='120'/><line x1='225' y1='150' x2='400' y2='150'/></g>"
    "<path d='M40 200 L110 120 L135 138 L165 96 L215 200 Z' fill='rgba(255,255,255,.06)'/></svg>")
DIBUJO_PIE = (
    "<svg viewBox='0 0 240 70' width='200' xmlns='http://www.w3.org/2000/svg' fill='none' stroke='#D9C9A0' stroke-width='1.6'>"
    "<path d='M10 62 L70 40 L100 14 L116 8 L132 14 L162 40 L230 62'/>"
    "<path d='M104 20 L116 28 L128 20' /><path d='M10 62 H230'/></svg>")


def hero(kicker, titulo, subtitulo, chico=False):
    """Devuelve el HTML del banner guinda de la parte superior (chico=True: versión compacta)."""
    return (f"<div class='hero{' chico' if chico else ''}'>{DIBUJO_BANNER}<div class='kicker'>{escape(kicker)}<i></i></div>"
            f"<div class='titulo'>{escape(titulo)}</div><div class='sub'>{escape(subtitulo)}</div></div>")


def encabezado(kicker, titulo, subtitulo):
    """Muestra el banner compacto con el que empieza cada página."""
    st.markdown(hero(kicker, titulo, subtitulo, chico=True), unsafe_allow_html=True)


def metricas(tarjetas):
    """Muestra una fila de tarjetas de números. tarjetas: [(icono, título, valor, nota), ...]."""
    html = "".join(
        f"<div class='met'><div class='ico'>{icono(ico, 24)}</div><div><div class='t'>{escape(str(titulo))}</div>"
        f"<div class='v'>{escape(str(valor))}</div>" + (f"<div class='n'>{escape(str(nota))}</div>" if nota else "")
        + "</div></div>" for ico, titulo, valor, nota in tarjetas)
    st.markdown(f"<div class='metricas'>{html}</div>", unsafe_allow_html=True)


@contextmanager
def panel(titulo, ico="barras"):
    """Tarjeta blanca con cabecera guinda. Uso: `with panel("Título", "libro"):` y dentro, los elementos."""
    with st.container(border=True):
        st.markdown(f"<div class='cab-panel'>{icono(ico, 20)}{escape(titulo)}</div>", unsafe_allow_html=True)
        yield


def resultado(etiqueta, numero, mensaje, tono="ok"):
    """Muestra un resultado grande. tono: ok (verde), alerta (amarillo) o malo (rojo)."""
    st.markdown(f"<div class='resultado {tono}'><div class='etq'>{escape(etiqueta)}</div>"
                f"<div class='num'>{escape(str(numero))}</div><div class='msg'>{escape(mensaje)}</div></div>",
                unsafe_allow_html=True)


def barra(porcentaje):
    """Devuelve el HTML de una barra de progreso (0 a 100)."""
    return f"<div class='barra'><div style='width:{max(0, min(100, porcentaje)):.0f}%'></div></div>"


ROMANOS = {"I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "(E)"}


def bonito(nombre):
    """'CÁLCULO EN VARIAS VARIABLES' -> 'Cálculo en varias variables' ('FÍSICA I' -> 'Física I')."""
    palabras = str(nombre).split()
    return " ".join(p if p in ROMANOS else (p.lower() if i else p.capitalize())
                    for i, p in enumerate(palabras))


def estado_dato(cargado, texto):
    """Devuelve una línea HTML con un punto verde (cargado) o gris (falta)."""
    clase, punto = ("si", "●") if cargado else ("no", "○")
    return f"<span class='{clase}'>{punto}</span> {escape(texto)}<br>"


def aplicar_estilo():
    """Aplica el CSS y la tarjeta de datos del menú."""
    st.markdown(CSS, unsafe_allow_html=True)

    libreta = st.session_state.get("libreta")
    malla = st.session_state.get("malla_anio", 2025)  # la malla siempre está disponible
    plan = st.session_state.get("plan")
    with st.sidebar:
        st.markdown(
            "<div class='tarjeta-datos'><b>Datos cargados</b>"
            + estado_dato(libreta is not None, "Libreta" + (f" ({len(libreta)} cursos)" if libreta is not None else ""))
            + estado_dato(True, f"Malla {malla}")
            + estado_dato(plan is not None, "Plan de funcionamiento")
            + "</div>"
            f"<div class='pie-sidebar'>{DIBUJO_PIE}<br><span>— UNSA —</span></div>",
            unsafe_allow_html=True)


SUAVES = ["#F3DDE1", "#F8EBC6", "#FBE3D6", "#EBDDEB", "#EFE6DA", "#E4E4E9"]  # un color suave por curso


def mostrar_horario(horario, con_aula=True):
    """Muestra un horario (lista de grupos con bloques) como tabla: franjas en filas, días en columnas."""
    texto, cursos = grilla_horario(horario, con_aula)
    nombres = sorted(set(cursos.to_numpy().ravel()) - {""})
    colores = {curso: SUAVES[i % len(SUAVES)] for i, curso in enumerate(nombres)}
    pintado = texto.style.apply(lambda _: cursos.map(lambda c: f"background-color: {colores[c]}" if c else ""),
                                axis=None)
    st.table(pintado)
