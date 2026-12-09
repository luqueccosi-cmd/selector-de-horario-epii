"""Estilo común: se llama una vez desde app.py y vale para todas las páginas."""
from html import escape

import plotly.express as px
import streamlit as st

AZUL = "#1F3A5F"
AZUL_OSCURO = "#18253F"   # fondo del menú lateral
DORADO = "#C8963E"
DORADO_CLARO = "#F0C575"
PALETA = [AZUL, DORADO, "#4F7CAC", "#7A9E7E", "#A65E5E", "#8E7CC3", "#5FA8A8", "#9AA5B1"]

CSS = f"""
<style>
/* ---------- Contenido principal ---------- */
.block-container {{ padding-top: 4.5rem; max-width: 1200px; }}
h1 {{ color: {AZUL}; font-weight: 700; }}
h2, h3 {{ color: {AZUL}; }}

/* Tarjetas: métricas y contenedores con borde */
[data-testid="stMetric"] {{
    background: white; border: 1px solid #DDE2EA; border-left: 4px solid {DORADO};
    border-radius: 14px; padding: 14px 18px; box-shadow: 0 4px 14px rgba(24,37,63,.06); }}
[data-testid="stMetricLabel"] {{ color: #5B6675; }}
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: white; border-radius: 14px; box-shadow: 0 4px 14px rgba(24,37,63,.06); }}

/* Banner de bienvenida */
.hero {{ background: linear-gradient(120deg, {AZUL_OSCURO}, #2F5D94); color: white;
    border-radius: 18px; padding: 28px 32px; margin-bottom: 1.2rem;
    box-shadow: 0 10px 24px rgba(24,37,63,.25); }}
.hero h1 {{ color: white; margin: 0 0 .3rem 0; font-size: 2rem; padding: 0; }}
.hero p {{ color: #C9D6EA; margin: 0; font-size: 1.05rem; }}

/* ---------- Tarjetas del panel ---------- */
.tarjeta {{ border-radius: 20px; padding: 18px 20px; height: 100%; min-height: 130px; }}
.t-alta {{ min-height: 264px; }}
.t-amarillo {{ background: #FFF2C6; }}
.t-azul {{ background: #D9EEFB; }}
.t-lila {{ background: #E8DEFA; }}
.t-blanca {{ background: white; border: 1px solid #E3E7EE; box-shadow: 0 4px 14px rgba(24,37,63,.05); }}
.t-oscura {{ background: {AZUL_OSCURO}; color: #D5DDEB; }}
.t-oscura .t-titulo, .t-oscura .t-numero {{ color: white; }}
.t-titulo {{ font-size: .85rem; font-weight: 600; color: #4A5568; }}
.t-numero {{ font-size: 2.3rem; font-weight: 700; color: {AZUL_OSCURO}; line-height: 1.15; margin-top: .2rem; }}
.t-nota {{ font-size: .8rem; color: #6B7686; margin-top: .2rem; }}
.t-oscura .t-nota {{ color: #9FB0CC; }}
.t-saludo {{ font-size: 1.35rem; font-weight: 700; color: white; margin-bottom: .4rem; }}
.barra {{ height: 10px; border-radius: 99px; background: #E3E7EE; overflow: hidden; margin: .7rem 0 .4rem 0; }}
.barra div {{ height: 100%; background: {DORADO}; border-radius: 99px; }}
.fila {{ display: flex; justify-content: space-between; gap: 8px; padding: 8px 0;
    border-bottom: 1px solid #EEF0F4; font-size: .88rem; }}
.t-oscura .fila {{ border-bottom: 1px solid rgba(255,255,255,.12); }}
.pildora {{ background: #DCEBFA; color: #1F5FA8; border-radius: 99px; padding: 1px 10px;
    font-size: .72rem; font-weight: 600; white-space: nowrap; }}

/* ---------- Menú lateral oscuro ---------- */
[data-testid="stSidebar"] {{
    background: {AZUL_OSCURO}; border-radius: 0 26px 26px 0;
    box-shadow: 6px 0 24px rgba(24,37,63,.18); }}
[data-testid="stSidebar"] * {{ color: #C9D3E3; }}

/* Títulos de sección del menú */
[data-testid="stSidebarNav"] span[data-testid="stNavSectionHeader"],
[data-testid="stSidebarNav"] header {{
    color: #7F90AE !important; text-transform: uppercase; font-size: .7rem;
    letter-spacing: .08em; margin-top: .8rem; }}

/* Cada opción: píldora redondeada */
[data-testid="stSidebarNav"] a {{
    border-radius: 12px; padding: .55rem .8rem; margin: 2px 0; transition: background .15s; }}
[data-testid="stSidebarNav"] a:hover {{ background: rgba(255,255,255,.08); }}

/* Opción activa: resaltada en dorado */
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: rgba(200,150,62,.20); }}
[data-testid="stSidebarNav"] a[aria-current="page"] * {{ color: {DORADO_CLARO} !important; font-weight: 600; }}

/* Tarjeta "Datos cargados" */
.tarjeta-datos {{ background: rgba(255,255,255,.07); border-radius: 16px;
    padding: 14px 16px; margin-top: 1rem; font-size: .9rem; line-height: 1.9; }}
.tarjeta-datos b {{ color: white; display: block; margin-bottom: .2rem; }}
.tarjeta-datos .si {{ color: #7FD19A; }}
.tarjeta-datos .no {{ color: #8795AE; }}
</style>
"""


def estado(cargado, texto):
    """Devuelve una línea HTML con un punto verde (cargado) o gris (falta)."""
    clase, punto = ("si", "●") if cargado else ("no", "○")
    return f"<span class='{clase}'>{punto}</span> {texto}<br>"


def tarjeta(color, titulo, numero="", nota="", extra="", alta=False):
    """Devuelve el HTML de una tarjeta. color: amarillo, azul, lila, blanca u oscura.

    Los textos se escapan para que un archivo con HTML no pueda alterar la página.
    """
    return (f"<div class='tarjeta t-{color}{' t-alta' if alta else ''}'><div class='t-titulo'>{escape(str(titulo))}</div>"
            + (f"<div class='t-numero'>{escape(str(numero))}</div>" if numero != "" else "")
            + (f"<div class='t-nota'>{escape(str(nota))}</div>" if nota else "")
            + extra + "</div>")


ROMANOS = {"I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "(E)"}


def bonito(nombre):
    """'CÁLCULO EN VARIAS VARIABLES' -> 'Cálculo en varias variables' ('FÍSICA I' -> 'Física I')."""
    palabras = str(nombre).split()
    return " ".join(p if p in ROMANOS else (p.lower() if i else p.capitalize())
                    for i, p in enumerate(palabras))


def barra(porcentaje):
    """Devuelve el HTML de una barra de progreso (0 a 100)."""
    return f"<div class='barra'><div style='width:{max(0, min(100, porcentaje)):.0f}%'></div></div>"


def aplicar_estilo():
    """Aplica el CSS, la paleta de las gráficas y la tarjeta de datos cargados del menú."""
    st.markdown(CSS, unsafe_allow_html=True)
    px.defaults.color_discrete_sequence = PALETA
    px.defaults.template = "plotly_white"

    libreta = st.session_state.get("libreta")
    malla = st.session_state.get("malla_anio", 2025)  # la malla siempre está disponible
    plan = st.session_state.get("plan")
    with st.sidebar:
        st.markdown(
            "<div class='tarjeta-datos'><b>Datos cargados</b>"
            + estado(libreta is not None, "Libreta" + (f" ({len(libreta)} cursos)" if libreta is not None else ""))
            + estado(True, f"Malla {malla}")
            + estado(plan is not None, "Plan de funcionamiento")
            + "</div>", unsafe_allow_html=True)
