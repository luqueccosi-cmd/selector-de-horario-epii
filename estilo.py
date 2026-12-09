"""Estilo común: se llama una vez desde app.py y vale para todas las páginas."""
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


def aplicar_estilo():
    """Aplica el CSS, la paleta de las gráficas y la tarjeta de datos cargados del menú."""
    st.markdown(CSS, unsafe_allow_html=True)
    px.defaults.color_discrete_sequence = PALETA
    px.defaults.template = "plotly_white"

    libreta = st.session_state.get("libreta")
    malla = st.session_state.get("malla_anio")
    plan = st.session_state.get("plan")
    with st.sidebar:
        st.markdown(
            "<div class='tarjeta-datos'><b>Datos cargados</b>"
            + estado(libreta is not None, "Libreta" + (f" ({len(libreta)} cursos)" if libreta is not None else ""))
            + estado(malla is not None, f"Malla {malla}" if malla else "Malla")
            + estado(plan is not None, "Plan de funcionamiento")
            + "</div>", unsafe_allow_html=True)
