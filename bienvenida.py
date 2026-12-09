"""Pantalla de bienvenida: ingresar o crear una cuenta."""
import streamlit as st

from estilo import DIBUJO_BANNER, icono
from logica.cuentas import crear_cuenta, iniciar_sesion

CSS_BIENVENIDA = """
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { padding-top: 3rem !important; }
.st-key-tarjeta_login { background: white; border: 1px solid #E9E5DA; border-radius: 18px; overflow: hidden;
  box-shadow: 0 14px 34px rgba(23,52,95,.14); gap: 0; }
.st-key-tarjeta_login [data-testid="stForm"] { border: none; padding: 0; }
.st-key-tarjeta_login [data-testid="stTabs"] { padding: 1rem 2rem 1.8rem; }
.bienvenida { position: relative; overflow: hidden; padding: 2rem 2rem 1.7rem;
  background: linear-gradient(135deg, #0F2748, #17345F); }
.bienvenida > svg { position: absolute; right: 0; top: 0; height: 100%; width: 70%; }
.bienvenida .marca { display: flex; align-items: center; gap: .6rem; position: relative; color: white; font-weight: 600; }
.bienvenida .marca span { background: #C9A24D; border-radius: 10px; padding: .4rem; display: flex; }
.bienvenida h1 { position: relative; font-family: Georgia, serif !important; color: white !important;
  font-size: 1.7rem !important; line-height: 1.2; margin: 1.1rem 0 .3rem !important; padding: 0 !important; }
.bienvenida p { position: relative; color: #D5DCE8 !important; margin: 0; font-size: .95rem; }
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
    _, centro, _ = st.columns([1, 1.5, 1])
    with centro, st.container(key="tarjeta_login"):
        st.markdown(
            f"<div class='bienvenida'>{DIBUJO_BANNER}"
            f"<div class='marca'><span>{icono('barras', 22, '#0F2748')}</span>EPII · UNSA</div>"
            "<h1>Tu vida académica</h1>"
            "<p>Libreta, malla, horarios y aulas en un solo lugar.</p></div>",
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
    return False
