"""Estilo común: se llama una vez desde app.py y vale para todas las páginas."""
from contextlib import contextmanager
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

import streamlit as st

from logica.horarios import franjas_de_bloque
from logica.utilidades import DIAS, minutos_a_hora

AZUL = "#17345F"
AZUL_OSCURO = "#0F2748"
DORADO = "#C9A24D"
TEXTO = "#1D2B45"
PALETA = [AZUL, DORADO, "#4F7CAC", "#7A9E7E", "#A65E5E", "#8E7CC3", "#5FA8A8", "#9AA5B1"]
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
h1, h2, h3, [data-testid="stHeading"] * {{ font-family: {SERIF} !important; color: {AZUL}; }}
h1 {{ font-weight: 700; }}

[data-testid="stMetric"] {{ background: white; border: 1px solid #E9E5DA; border-radius: 14px;
    padding: 14px 18px; box-shadow: 0 2px 10px rgba(23,52,95,.05); }}
[data-testid="stMetricLabel"] {{ color: #6B7585; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: white; border-radius: 14px;
    border-color: #E9E5DA; box-shadow: 0 2px 10px rgba(23,52,95,.05); }}

/* ---------- Banner ---------- */
.hero {{ position: relative; overflow: hidden; border-radius: 16px; padding: 34px 40px; min-height: 170px;
    background: linear-gradient(100deg, {AZUL_OSCURO} 0%, #17407A 62%, #1F5596 100%);
    box-shadow: 0 10px 26px rgba(15,39,72,.22); }}
.hero .kicker {{ color: #C9D6EA; font-size: .7rem; letter-spacing: .22em; display: flex; align-items: center; gap: 12px; }}
.hero .kicker i {{ display: inline-block; width: 38px; height: 2px; background: {DORADO}; }}
.hero .titulo {{ font-family: {SERIF}; color: white; font-size: 2.1rem; line-height: 1.2; margin: .6rem 0 .5rem 0; max-width: 62%; }}
.hero .sub {{ color: #D5DEEE; max-width: 55%; }}
.hero svg {{ position: absolute; right: 0; top: 0; height: 100%; width: 46%; }}

/* ---------- Encabezado compacto de las páginas ---------- */
.hero.chico {{ padding: 24px 34px; min-height: 0; margin-bottom: 1.2rem; }}
.hero.chico .titulo {{ font-size: 1.8rem; margin: .4rem 0 .3rem 0; max-width: 70%; }}
.hero.chico .sub {{ max-width: 65%; font-size: .95rem; }}

/* ---------- Tarjetas de números ---------- */
.metricas {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; margin: .2rem 0 1rem 0; }}
.met {{ background: white; border: 1px solid #E9E5DA; border-radius: 14px; padding: 16px 18px;
    display: flex; align-items: center; gap: 14px; box-shadow: 0 2px 10px rgba(23,52,95,.05); }}
.met .ico {{ width: 46px; height: 46px; border-radius: 12px; background: #EAF0F8; color: {AZUL};
    display: flex; align-items: center; justify-content: center; flex: none; }}
.met .t {{ font-size: .78rem; color: #5B6675; }}
.met .v {{ font-family: {SERIF}; font-size: 1.75rem; font-weight: 700; color: {AZUL}; line-height: 1.15; }}
.met .n {{ font-size: .75rem; color: #8A93A5; }}

/* ---------- Paneles con cabecera azul ---------- */
.cab-panel {{ margin: -1rem -1rem .6rem -1rem; background: {AZUL}; color: white; padding: 12px 18px;
    border-radius: 13px 13px 0 0; display: flex; align-items: center; gap: 10px;
    font-family: {SERIF}; font-size: 1.02rem; font-weight: 700; }}
.cab-panel svg {{ color: {DORADO}; }}

/* ---------- Resultado destacado ---------- */
.resultado {{ border-radius: 14px; padding: 22px 24px; text-align: center; border: 1px solid transparent; }}
.resultado .etq {{ font-size: .8rem; color: #5B6675; }}
.resultado .num {{ font-family: {SERIF}; font-size: 3.4rem; font-weight: 700; color: {AZUL}; line-height: 1.1; }}
.resultado .msg {{ font-size: .95rem; color: {TEXTO}; margin-top: .3rem; }}
.resultado.ok {{ background: #EAF6EE; border-color: #CBE6D4; }}
.resultado.alerta {{ background: #FFF6DE; border-color: #EFDDA9; }}
.resultado.malo {{ background: #FDECEC; border-color: #F2C9C9; }}

/* ---------- Controles ---------- */
[data-baseweb="select"] > div, [data-baseweb="input"], [data-testid="stNumberInput"] input {{ border-radius: 10px; }}
.stButton > button, .stDownloadButton > button {{ border-radius: 10px; font-weight: 600; }}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{ background: {AZUL}; border-color: {AZUL}; color: white; }}

/* ---------- Fila de resumen ---------- */
.resumen {{ display: flex; align-items: center; gap: 0; margin: 1.2rem 0 .4rem 0; }}
.resumen .saludo {{ flex: 1.6; padding-right: 20px; }}
.resumen .saludo .hola {{ font-family: {SERIF}; font-size: 1.6rem; font-weight: 700; color: {AZUL}; }}
.resumen .saludo .nota {{ color: #5B6675; font-size: .92rem; }}
.stat {{ flex: 1; display: flex; align-items: center; gap: 12px; padding: 0 22px; border-left: 1px solid #E3DED1; }}
.stat .ico {{ color: {DORADO}; }}
.stat .t {{ font-size: .75rem; color: #5B6675; }}
.stat .v {{ font-size: 1.3rem; font-weight: 700; color: {AZUL}; }}
.stat .v small {{ font-size: .9rem; font-weight: 500; color: #5B6675; }}
.barra {{ height: 7px; border-radius: 99px; background: #E4E7EC; overflow: hidden; margin-top: 4px; min-width: 130px; }}
.barra div {{ height: 100%; background: {AZUL}; border-radius: 99px; }}
.semestre {{ flex: .8; margin-left: 22px; background: #FBF3E0; border: 1px solid #EBDDB8; border-radius: 12px;
    padding: 8px 14px; text-align: center; }}
.semestre .t {{ font-size: .72rem; color: #6B5A2A; }}
.semestre b {{ font-family: {SERIF}; font-size: 1.1rem; color: {AZUL}; }}

/* ---------- Tarjetas de herramientas (clicables) ---------- */
.seccion {{ font-family: {SERIF}; font-size: 1.5rem; font-weight: 700; color: {AZUL}; margin: 1.2rem 0 .8rem 0; }}
[class*="st-key-herr_"] {{ position: relative; background: white; border: 1px solid #E9E5DA; border-radius: 14px;
    box-shadow: 0 2px 10px rgba(23,52,95,.05); transition: box-shadow .15s, transform .15s; }}
[class*="st-key-herr_"]:hover {{ box-shadow: 0 8px 20px rgba(23,52,95,.13); transform: translateY(-2px); }}
[class*="st-key-herr_"] a {{ position: absolute; inset: 0; opacity: 0; z-index: 5; }}
.herr {{ display: flex; align-items: center; gap: 14px; padding: 16px 18px; }}
.herr .caja {{ width: 46px; height: 46px; border-radius: 12px; background: #EAF0F8; color: {AZUL};
    display: flex; align-items: center; justify-content: center; flex: none; }}
.herr .nombre {{ font-family: {SERIF}; font-size: 1.1rem; font-weight: 700; color: {AZUL}; }}
.herr .desc {{ font-size: .8rem; color: #5B6675; }}
.herr .flecha {{ margin-left: auto; color: {DORADO}; font-size: 1.4rem; }}

/* ---------- Tarjetas inferiores ---------- */
.panel {{ background: white; border: 1px solid #E9E5DA; border-radius: 14px; overflow: hidden;
    box-shadow: 0 2px 10px rgba(23,52,95,.05); height: 100%; }}
.panel .cab {{ background: {AZUL}; color: white; padding: 13px 18px; display: flex; align-items: center; gap: 10px;
    font-family: {SERIF}; font-size: 1.05rem; font-weight: 700; }}
.panel .cab svg {{ color: {DORADO}; }}
.panel.clara .cab {{ background: white; color: {AZUL}; border-bottom: 2px solid #EBDDB8; }}
.panel .cuerpo {{ padding: 6px 18px 14px 18px; }}
.clase {{ display: flex; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid #EFEBE0; }}
.clase:last-child {{ border-bottom: 0; }}
.clase .dia {{ background: #F4F1E8; border-radius: 10px; width: 46px; padding: 4px 0; text-align: center; flex: none; }}
.clase .dia small {{ display: block; font-size: .65rem; color: #6B7585; }}
.clase .dia b {{ font-size: 1.05rem; color: {AZUL}; }}
.clase .tit {{ font-weight: 600; font-size: .9rem; color: {TEXTO}; }}
.clase .det {{ font-size: .78rem; color: #6B7585; }}
.pildora {{ margin-left: auto; background: #FBF3E0; color: #7A6320; border-radius: 99px; padding: 2px 12px;
    font-size: .72rem; font-weight: 600; white-space: nowrap; }}
.vacio {{ color: #6B7585; font-size: .9rem; padding: 14px 0; }}
.avance {{ display: flex; align-items: center; gap: 22px; padding: 18px; }}
.dona {{ position: relative; width: 140px; height: 140px; border-radius: 50%; flex: none;
    background: conic-gradient({AZUL} calc(var(--p) * 1%), #E4E7EC 0); }}
.dona div {{ position: absolute; inset: 15px; background: white; border-radius: 50%; display: flex;
    flex-direction: column; align-items: center; justify-content: center; }}
.dona b {{ font-family: {SERIF}; font-size: 1.7rem; color: {AZUL}; }}
.dona span {{ font-size: .7rem; color: #6B7585; }}
.datos {{ flex: 1; border-left: 1px solid #E3DED1; padding-left: 18px; }}
.datos .f {{ display: flex; align-items: center; gap: 10px; padding: 9px 0; font-size: .88rem; color: {TEXTO}; }}
.datos .f svg {{ color: {DORADO}; }}
.datos .f b {{ margin-left: auto; color: {AZUL}; }}
.st-key-proximas {{ position: relative; }}
.st-key-proximas a {{ position: absolute; top: 12px; right: 18px; z-index: 5; color: {DORADO} !important; font-size: .85rem; }}
.st-key-proximas a * {{ color: #E3C478 !important; }}

/* ---------- Menú lateral claro ---------- */
[data-testid="stSidebarHeader"] {{ height: auto; padding: 1.2rem 1rem .4rem 1rem; }}
[data-testid="stSidebarHeader"] img, img[data-testid="stLogo"] {{ height: 3.4rem !important; max-width: none !important; }}
[data-testid="stSidebar"] {{ background: #FCFBF8; border-right: 1px solid #ECE8DE; }}
[data-testid="stSidebar"] * {{ color: {TEXTO}; }}
[data-testid="stSidebarNav"] span[data-testid="stNavSectionHeader"], [data-testid="stSidebarNav"] header {{
    color: #8A93A5 !important; text-transform: uppercase; font-size: .68rem; letter-spacing: .1em; margin-top: .9rem; }}
[data-testid="stSidebarNav"] a {{ border-radius: 12px; padding: .55rem .8rem; margin: 2px 0; transition: background .15s; }}
[data-testid="stSidebarNav"] a:hover {{ background: #F1EEE6; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: {AZUL}; box-shadow: 0 4px 10px rgba(23,52,95,.25); }}
[data-testid="stSidebarNav"] a[aria-current="page"] * {{ color: white !important; font-weight: 600; }}
.tarjeta-datos {{ background: white; border: 1px solid #E9E5DA; border-radius: 14px; padding: 12px 14px;
    margin-top: 1rem; font-size: .85rem; line-height: 1.8; }}
.tarjeta-datos b {{ display: block; color: {AZUL}; margin-bottom: .1rem; }}
.tarjeta-datos .si {{ color: #3E8E5A; }}
.tarjeta-datos .no {{ color: #A0A8B5; }}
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
    """Devuelve el HTML del banner azul de la parte superior (chico=True: versión compacta)."""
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
    """Tarjeta blanca con cabecera azul. Uso: `with panel("Título", "libro"):` y dentro, los elementos."""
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


CSS_HORARIO = (
    "<style>"
    ".hpdf-caja{max-width:100%;overflow-x:auto;background:white;padding:4px 0 8px}"
    ".hpdf-titulo{font:600 1.15rem Arial,sans-serif;margin:0 0 6px;color:#222}"
    ".hpdf-datos{border:2px solid #333;border-radius:3px;padding:6px 10px;margin-bottom:6px;font:.88rem Arial,sans-serif;"
    "color:#222;display:flex;flex-wrap:wrap;gap:4px 28px}"
    ".hpdf{border-collapse:collapse;width:100%;table-layout:fixed;font-family:Arial,sans-serif}"
    ".hpdf th,.hpdf td{border:1.5px solid #333;padding:4px 5px;text-align:center;vertical-align:middle;color:#111}"
    ".hpdf th{font-size:.9rem;font-weight:700;background:white}"
    ".hpdf td.hora{width:96px;font-weight:700;font-size:.82rem;white-space:nowrap}"
    ".hpdf td.clase{font-weight:700;font-size:.82rem;line-height:1.25;background:white}"
    ".hpdf td.clase small{display:block;font-weight:700;font-size:.78rem}"
    ".hpdf td.vacia{height:30px}"
    "@media (max-width:700px){.hpdf{min-width:560px}.hpdf td.clase{font-size:.7rem}}"
    "</style>")


def tabla_horario(horario, nombre="", escuela="INGENIERÍA INDUSTRIAL"):
    """Devuelve el horario como una tabla HTML igual a la de la matrícula (lunes a viernes, una fila por franja)."""
    franjas = sorted({f for g in horario for _, ini, fin, _ in g["bloques"] for f in franjas_de_bloque(ini, fin)})
    inicio_de, tapadas = {}, set()  # inicio_de[(fila, dia)] = (cuántas filas ocupa, grupo, aula)
    for grupo in horario:
        for dia, ini, fin, aula in grupo["bloques"]:
            filas = [k for k, (a, b) in enumerate(franjas) if a >= ini and b <= fin]
            inicio_de[(filas[0], dia)] = (len(filas), grupo, aula)
            tapadas.update((k, dia) for k in filas[1:])

    # Todo en una sola línea: Streamlit trata las líneas con sangría o vacías como código
    filas_html = []
    for k, (ini, fin) in enumerate(franjas):
        celdas = [f"<td class='hora'>{minutos_a_hora(ini)}/{minutos_a_hora(fin)}</td>"]
        for dia in DIAS:
            if (k, dia) in tapadas:
                continue
            if (k, dia) in inicio_de:
                alto, grupo, aula = inicio_de[(k, dia)]
                celdas.append(f"<td class='clase' rowspan='{alto}'>{escape(grupo['curso'])}"
                              f"<small>({escape(aula)}) Grupo {escape(grupo['grupo'])}</small></td>")
            else:
                celdas.append("<td class='vacia'></td>")
        filas_html.append("<tr>" + "".join(celdas) + "</tr>")

    fecha = datetime.now(ZoneInfo("America/Lima")).strftime("%Y/%m/%d")
    datos = (f"<span><b>NOMBRE:</b> {escape(nombre) or '—'}</span><span><b>ESCUELA:</b> {escape(escuela)}</span>"
             f"<span><b>FECHA:</b> {fecha}</span>")
    cabecera = "<tr><th></th>" + "".join(f"<th>{escape(d)}</th>" for d in DIAS) + "</tr>"
    return (CSS_HORARIO + "<div class='hpdf-caja'><div class='hpdf-titulo'>Horario Personalizado</div>"
            f"<div class='hpdf-datos'>{datos}</div><table class='hpdf'>{cabecera}{''.join(filas_html)}</table></div>")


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
