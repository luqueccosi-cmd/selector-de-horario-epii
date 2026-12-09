"""Pantalla de bienvenida: pide tu nombre y entras. No hay contraseña ni se guarda nada."""
import streamlit as st

from estilo import DIBUJO_BANNER, icono

CSS_BIENVENIDA = """
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.bienvenida { position: relative; overflow: hidden; border-radius: 18px; padding: 2.2rem 2rem 1.6rem;
  background: linear-gradient(135deg, #0F2748, #17345F); color: white; margin-top: 2.5rem; }
.bienvenida .marca { display: flex; align-items: center; gap: .7rem; margin-bottom: 1.2rem; position: relative; }
.bienvenida .marca span { background: #C9A24D; border-radius: 12px; padding: .5rem; display: flex; }
.bienvenida h1, .bienvenida p { position: relative; color: white !important; }
.bienvenida h1 { font-family: Georgia, serif !important; font-size: 2rem; margin: 0 0 .4rem; }
.bienvenida p { color: #D5DCE8 !important; margin: 0; }
.nota-privacidad { text-align: center; color: #6B7488; font-size: .8rem; margin-top: .8rem; }
</style>
"""


def mostrar():
    """Dibuja la bienvenida. Devuelve True cuando la persona ya entró."""
    if st.session_state.get("entro"):
        return True

    st.markdown(CSS_BIENVENIDA, unsafe_allow_html=True)
    _, centro, _ = st.columns([1, 1.6, 1])
    with centro:
        st.markdown(
            f"<div class='bienvenida'>{DIBUJO_BANNER}"
            f"<div class='marca'><span>{icono('barras', 26, '#0F2748')}</span><b>EPII · UNSA</b></div>"
            "<h1>Bienvenido a tu vida académica</h1>"
            "<p>Libreta, malla, horarios y aulas de Ingeniería Industrial en un solo lugar.</p></div>",
            unsafe_allow_html=True)
        with st.form("entrada"):
            nombre = st.text_input("¿Cómo te llamas?", placeholder="Tu nombre (opcional)")
            if st.form_submit_button("Entrar", type="primary", use_container_width=True):
                st.session_state["nombre"] = st.session_state["w_nombre"] = nombre.strip()
                st.session_state["entro"] = True
                st.rerun()
        st.markdown("<div class='nota-privacidad'>No pedimos contraseña ni guardamos tus datos: "
                    "todo se queda en esta sesión.</div>", unsafe_allow_html=True)
    return False
