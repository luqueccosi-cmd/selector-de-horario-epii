"""Pantalla de bienvenida: ingresar o crear una cuenta."""
import streamlit as st

from estilo import DIBUJO_BANNER, icono
from logica.cuentas import crear_cuenta, iniciar_sesion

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


def entrar(nombre, correo):
    """Guarda quién entró en la sesión y recarga la página."""
    st.session_state["nombre"] = st.session_state["w_nombre"] = nombre
    st.session_state["usuario"] = correo.strip().lower()
    st.session_state["entro"] = True
    st.rerun()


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
        ingresar, registrar = st.tabs(["Ingresar", "Crear cuenta"])
        with ingresar, st.form("ingreso"):
            correo = st.text_input("Correo", placeholder="tucorreo@unsa.edu.pe")
            clave = st.text_input("Contraseña", type="password")
            if st.form_submit_button("Ingresar", type="primary", use_container_width=True):
                nombre = iniciar_sesion(correo, clave)
                if nombre is None:
                    st.error("Correo o contraseña incorrectos.")
                else:
                    entrar(nombre, correo)
        with registrar, st.form("registro"):
            nombre = st.text_input("¿Cómo te llamas?", placeholder="Tu nombre")
            correo = st.text_input("Correo", placeholder="tucorreo@unsa.edu.pe", key="correo_nuevo")
            clave = st.text_input("Contraseña (mínimo 6 caracteres)", type="password", key="clave_nueva")
            if st.form_submit_button("Crear cuenta", type="primary", use_container_width=True):
                try:
                    crear_cuenta(nombre, correo, clave)
                    entrar(nombre.strip(), correo)
                except ValueError as error:
                    st.error(str(error))
        st.markdown("<div class='nota-privacidad'>Tu contraseña se guarda cifrada. "
                    "Tus notas y horarios no se guardan: los subes tú.</div>", unsafe_allow_html=True)
    return False
