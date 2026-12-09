"""Estilo común: se llama una vez al inicio de cada página."""
import plotly.express as px
import streamlit as st

AZUL = "#1F3A5F"
DORADO = "#C8963E"
PALETA = [AZUL, DORADO, "#4F7CAC", "#7A9E7E", "#A65E5E", "#8E7CC3", "#5FA8A8", "#9AA5B1"]

CSS = f"""
<style>
h1 {{ color: {AZUL}; font-weight: 700; border-bottom: 3px solid {DORADO};
      padding-bottom: .3rem; margin-bottom: 1rem; }}
h2, h3 {{ color: {AZUL}; }}
[data-testid="stMetric"] {{ background: white; border: 1px solid #DDE2EA;
      border-left: 4px solid {DORADO}; border-radius: 10px; padding: 12px 16px; }}
[data-testid="stMetricLabel"] {{ color: #5B6675; }}
[data-testid="stHorizontalBlock"] [data-testid="stVerticalBlockBorderWrapper"] {{ background: white; }}
.block-container {{ padding-top: 2.5rem; }}
</style>
"""


def aplicar_estilo():
    """Aplica el CSS, la paleta de las gráficas y el resumen de datos cargados en la barra lateral."""
    st.markdown(CSS, unsafe_allow_html=True)
    px.defaults.color_discrete_sequence = PALETA
    px.defaults.template = "plotly_white"

    with st.sidebar:
        st.markdown("**Datos cargados**")
        libreta, plan = st.session_state.get("libreta"), st.session_state.get("plan")
        st.write(f"{'✅' if libreta is not None else '⬜'} Libreta" +
                 (f" ({len(libreta)} cursos)" if libreta is not None else ""))
        st.write(f"✅ Malla {st.session_state['malla_anio']}" if "malla_anio" in st.session_state
                 else "⬜ Malla")
        st.write(f"{'✅' if plan is not None else '⬜'} Plan de funcionamiento")
