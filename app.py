"""Archivo principal: configura la página, aplica el estilo y arma el menú lateral."""
import streamlit as st

from cuenta import guardar_si_cambio, mostrar_ingreso
from estilo import aplicar_estilo
from graficos import preparar_estilo

# Se llama una sola vez aquí y vale para todas las páginas
st.set_page_config(page_title="App académica EPII", page_icon="🎓", layout="wide")
st.logo("assets/logo.svg", size="large")
aplicar_estilo()
preparar_estilo()  # colores de las gráficas de Matplotlib

# Primero el ingreso; el menú aparece cuando la persona entra
if "sesion" not in st.session_state:
    # con st.navigation una dirección como /Horarios también pasa por aquí y no salta el ingreso
    st.navigation([st.Page(mostrar_ingreso, title="Ingresar")], position="hidden").run()
    st.stop()

menu = st.navigation({
    "": [
        st.Page("paginas/0_Panel.py", title="Inicio", icon=":material/home:", default=True),
        st.Page("inicio.py", title="Cargar datos", icon=":material/upload_file:"),
    ],
    "Mi vida académica": [
        st.Page("paginas/1_Mi_libreta.py", title="Mi libreta", icon=":material/description:"),
        st.Page("paginas/2_Malla.py", title="Malla", icon=":material/account_tree:"),
        st.Page("paginas/3_Que_nota_necesito.py", title="¿Qué nota necesito?", icon=":material/calculate:"),
    ],
    "Horarios y aulas": [
        st.Page("paginas/4_Horarios.py", title="Horarios", icon=":material/calendar_month:"),
        st.Page("paginas/5_Horas_libres_grupo.py", title="Horas libres del grupo", icon=":material/groups:"),
        st.Page("paginas/6_Aulas_libres.py", title="Aulas libres", icon=":material/meeting_room:"),
    ],
})
# Salir guarda lo último y borra todo lo cargado en la sesión
if st.sidebar.button("Salir", icon=":material/logout:", use_container_width=True):
    guardar_si_cambio()
    st.session_state.clear()
    st.rerun()

# finally: el avance se guarda aunque la página se detenga con st.stop()
try:
    menu.run()
finally:
    guardar_si_cambio()
