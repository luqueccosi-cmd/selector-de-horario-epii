"""Pantalla de ingreso y guardado automático del avance (parte visual de logica/nube.py)."""
import base64
from pathlib import Path

import streamlit as st

from estilo import DIBUJO_BANNER, icono
from logica import nube
from logica.lector_plan import leer_plan
from logica.progreso import crear_progreso, leer_progreso
from logica.utilidades import nombre_corto

RUTA_PLANES = Path("datos/planes_funcionamiento")
FONDO = Path("assets/fondo_unsa.jpg")

CSS_BIENVENIDA = """
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { min-height: 100vh; display: flex; flex-direction: column; justify-content: center;
  padding-top: 2rem !important; padding-bottom: 2rem !important; }
.block-container > div { flex: 0 0 auto !important; height: auto !important; }
[data-testid="stElementContainer"]:has(style) { display: none; }
[data-testid="stHeader"] { background: transparent; }
.st-key-tarjeta_login p.aviso_login { text-align: center; color: #7D6E72; font-size: .8rem; line-height: 1.5;
  padding: 0 2rem 1.4rem; margin: 0; }
.st-key-tarjeta_login { background: white; border: 1px solid #EBE0E1; border-radius: 18px; overflow: hidden;
  box-shadow: 0 14px 34px rgba(101,10,27,.14); gap: 0; }
.st-key-tarjeta_login [data-testid="stForm"] { border: none; padding: 0; }
.st-key-tarjeta_login [data-testid="stTabs"] { padding: 1rem 2rem 1.8rem; }
.bienvenida { position: relative; overflow: hidden; padding: 2rem 2rem 1.7rem;
  background: linear-gradient(135deg, #45050F, #650A1B); }
.bienvenida > svg { position: absolute; right: 0; top: 0; height: 100%; width: 70%; }
.bienvenida .marca { display: flex; align-items: center; gap: .6rem; position: relative; color: white; font-weight: 600; }
.bienvenida .marca span { background: #C9A24D; border-radius: 10px; padding: .4rem; display: flex; }
.bienvenida h1 { position: relative; font-family: Georgia, serif !important; color: white !important;
  font-size: 1.7rem !important; line-height: 1.2; margin: 1.1rem 0 .3rem !important; padding: 0 !important; }
.bienvenida p { position: relative; color: #F1DCE0 !important; margin: 0; font-size: .95rem; }
</style>
"""


def proyecto():
    """Dirección y clave pública de Supabase, escritas en los «secrets» de Streamlit."""
    try:
        url, clave = st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"]
    except (KeyError, FileNotFoundError):
        url, clave = "", ""
    if not url or not clave:
        st.error("Falta configurar Supabase: agrega SUPABASE_URL y SUPABASE_KEY en los secrets.")
        st.stop()
    return url.rstrip("/"), clave


def aplicar_progreso(texto):
    """Copia un progreso guardado (texto JSON) a la sesión."""
    estado = st.session_state
    progreso = leer_progreso(texto)
    estado["nombre"], estado["w_nombre"] = progreso["nombre"], progreso["nombre"]
    estado["malla_anio"], estado["w_malla"] = progreso["malla_anio"], progreso["malla_anio"]
    for anio, codigos in progreso["simulados"].items():
        estado[f"simulados_{anio}"] = codigos
        estado[f"w_sim_{anio}"] = codigos
    if progreso["libreta"] is not None:
        estado["libreta"] = progreso["libreta"]
        estado.pop("datos_estudiante", None)  # el progreso no guarda DNI ni C.U.I.
    if progreso["mi_horario"] is not None:
        estado["mi_horario"] = progreso["mi_horario"]
    if progreso["plan_archivo"] and (RUTA_PLANES / progreso["plan_archivo"]).exists():
        estado["plan_archivo"] = progreso["plan_archivo"]
        estado["w_plan"] = RUTA_PLANES / progreso["plan_archivo"]


def progreso_actual():
    """El progreso de la sesión como texto JSON."""
    estado = st.session_state
    return crear_progreso(
        estado.get("nombre", ""), estado.get("malla_anio", 2025), estado.get("libreta"), estado.get("plan_archivo"),
        estado.get("mi_horario"), {a: estado.get(f"simulados_{a}", []) for a in (2017, 2025)})


def mis_horas_ocupadas():
    """(día, inicio, fin) de mi horario del semestre: es lo único que ve mi grupo."""
    return [(dia, ini, fin) for g in st.session_state.get("mi_horario") or [] for dia, ini, fin, _ in g["bloques"]]


def entrar(sesion):
    """Recupera lo guardado, carga el plan del semestre y recarga la página."""
    estado = st.session_state
    guardado = nube.cargar(proyecto(), sesion)
    if guardado:
        aplicar_progreso(guardado)
    if not estado.get("nombre"):
        estado["nombre"] = estado["w_nombre"] = sesion["nombre"]
    planes = sorted(RUTA_PLANES.glob("*.xlsx"), reverse=True)
    if planes:  # así Horarios y Aulas funcionan sin pasar antes por «Cargar datos»
        ruta = RUTA_PLANES / estado["plan_archivo"] if estado.get("plan_archivo") else planes[0]
        estado["plan"], estado["plan_archivo"] = leer_plan(ruta), ruta.name
    estado["sesion"] = sesion
    st.rerun()


def css_fondo():
    """Pone la imagen de la UNSA detrás de la pantalla de ingreso."""
    imagen = base64.b64encode(FONDO.read_bytes()).decode()
    return (f"<style>[data-testid='stApp'] {{ background: #EBE0E1 url(data:image/jpeg;base64,{imagen}) "
            "center / cover no-repeat fixed; }</style>")


def mostrar_ingreso():
    """Dibuja la pantalla para ingresar o crear una cuenta."""
    st.markdown(CSS_BIENVENIDA + css_fondo(), unsafe_allow_html=True)
    _, centro, _ = st.columns([1, 1.5, 1])
    with centro, st.container(key="tarjeta_login"):
        st.markdown(
            f"<div class='bienvenida'>{DIBUJO_BANNER}"
            f"<div class='marca'><span>{icono('barras', 22, '#45050F')}</span>EPII · UNSA</div>"
            "<h1>Tu vida académica</h1>"
            "<p>Libreta, malla, horarios y aulas en un solo lugar.</p></div>",
            unsafe_allow_html=True)
        ingresar, registrar = st.tabs(["Ingresar", "Crear cuenta"])
        with ingresar, st.form("ingreso"):
            correo = st.text_input("Correo", placeholder="tucorreo@unsa.edu.pe")
            clave = st.text_input("Contraseña", type="password")
            if st.form_submit_button("Ingresar", type="primary", use_container_width=True):
                try:
                    with st.spinner("Ingresando y cargando tus datos..."):
                        entrar(nube.iniciar_sesion(proyecto(), correo, clave))
                except ValueError as error:
                    st.error(str(error))
        with registrar, st.form("registro"):
            nombre = st.text_input("¿Cómo te llamas?", placeholder="Un solo nombre, ej.: Ana")
            correo = st.text_input("Correo", placeholder="tucorreo@unsa.edu.pe", key="correo_nuevo")
            clave = st.text_input("Contraseña (mínimo 6 caracteres)", type="password", key="clave_nueva")
            acepto = st.checkbox("Acepto que se guarden en la nube mis notas, malla y horario "
                                 "(no el DNI ni el C.U.I.). Si entro a un grupo, sus integrantes ven mi nombre y mis horas ocupadas. "
                                 "Puedo borrarlos cuando quiera.")
            if st.form_submit_button("Crear cuenta", type="primary", use_container_width=True):
                if not acepto:
                    st.error("Para crear la cuenta marca la casilla.")
                else:
                    try:
                        with st.spinner("Creando tu cuenta..."):
                            entrar(nube.crear_cuenta(proyecto(), nombre, correo, clave))
                    except ValueError as error:
                        st.error(str(error))
        st.markdown("<p class='aviso_login'>Proyecto estudiantil</p>", unsafe_allow_html=True)


def guardar_si_cambio():
    """Sube el progreso a la nube solo cuando algo cambió."""
    estado = st.session_state
    if "sesion" not in estado:
        return
    contenido = progreso_actual()
    if contenido != estado.get("guardado"):
        try:
            nube.guardar(proyecto(), estado["sesion"], contenido)
            nube.actualizar_en_grupos(proyecto(), estado["sesion"], nombre_corto(estado.get("nombre", "")),
                                      mis_horas_ocupadas())
            estado["guardado"] = contenido
        except ValueError as error:
            st.sidebar.warning(f"No se guardó tu avance: {error}")


def borrar_mis_datos():
    """Borra lo guardado en la nube y cierra la sesión."""
    nube.salir_de_todos(proyecto(), st.session_state["sesion"])
    nube.borrar(proyecto(), st.session_state["sesion"])
    st.session_state.clear()
    st.rerun()
