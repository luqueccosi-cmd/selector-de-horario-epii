"""Archivo principal: configura la página, aplica el estilo y arma el menú lateral."""
import streamlit as st

from bienvenida import mostrar
from estilo import aplicar_estilo
from graficos import preparar_estilo

# Se llama una sola vez aquí y vale para todas las páginas
st.set_page_config(page_title="App académica EPII", page_icon="🎓", layout="wide")
st.logo("assets/logo.svg", size="large")
aplicar_estilo()
preparar_estilo()  # colores de las gráficas de Matplotlib

# Primero la bienvenida; el menú aparece cuando la persona entra
if not mostrar():
    st.stop()

menu = st.navigation({
    "": [
        st.Page("pages/0_Panel.py", title="Inicio", icon=":material/home:", default=True),
        st.Page("inicio.py", title="Cargar datos", icon=":material/upload_file:"),
    ],
    "Mi vida académica": [
        st.Page("pages/1_Mi_libreta.py", title="Mi libreta", icon=":material/description:"),
        st.Page("pages/2_Malla.py", title="Malla", icon=":material/account_tree:"),
        st.Page("pages/3_Que_nota_necesito.py", title="¿Qué nota necesito?", icon=":material/calculate:"),
    ],
    "Horarios y aulas": [
        st.Page("pages/4_Horarios.py", title="Horarios", icon=":material/calendar_month:"),
        st.Page("pages/5_Horas_libres_grupo.py", title="Horas libres del grupo", icon=":material/groups:"),
        st.Page("pages/6_Aulas_libres.py", title="Aulas libres", icon=":material/meeting_room:"),
    ],
})
menu.run()

# Salir borra todo lo cargado en la sesión
if st.sidebar.button("Salir", icon=":material/logout:", use_container_width=True):
    st.session_state.clear()
    st.rerun()
