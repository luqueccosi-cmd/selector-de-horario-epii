"""Módulo 5: pantalla Horas libres del grupo."""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from cuenta import mis_horas_ocupadas, proyecto
from estilo import encabezado, metricas, panel
from graficos import mapa_libres
from logica import nube
from logica.horas_libres import (bloques_libres, franjas_ocupadas, libres_comunes, ocupadas_desde_excel, ocupadas_desde_pdf,
                                 ocupadas_desde_horario, ocupadas_desde_tabla, tabla_libres)
from logica.utilidades import DIAS, nombre_corto

encabezado("HORARIOS Y AULAS", "Horas libres del grupo",
           "Junta a tu grupo con un código y verás cuándo todos están libres.")

def cargar_de_mi_grupo():
    """Crear o unirse a un grupo con un código. Devuelve (nombres, ocupadas) de sus integrantes."""
    sesion = st.session_state["sesion"]
    nombre = nombre_corto(st.session_state.get("nombre", ""))
    nombres, ocupadas = [], []
    with panel("Mi grupo", "grupo"):
        izquierda, derecha = st.columns(2)
        if izquierda.button("Crear un grupo nuevo", icon=":material/group_add:"):
            codigo = nube.nuevo_codigo()
            nube.unirse(proyecto(), sesion, codigo, nombre, mis_horas_ocupadas())
            st.session_state["grupo"] = codigo
        with derecha.form("unirme", border=False):
            escrito = st.text_input("Código de invitación", placeholder="Ej.: K7M2PQ9X")
            if st.form_submit_button("Unirme"):
                try:
                    codigo = nube.limpiar_codigo(escrito)
                    nube.unirse(proyecto(), sesion, codigo, nombre, mis_horas_ocupadas())
                    if len(nube.integrantes(proyecto(), sesion, codigo)) == 1:  # no había nadie: código mal escrito
                        nube.salir_del_grupo(proyecto(), sesion, codigo)
                        st.error("No hay ningún grupo con ese código.")
                    else:
                        st.session_state["grupo"] = codigo
                except ValueError as error:
                    st.error(str(error))

        codigos = nube.mis_grupos(proyecto(), sesion)
        if not codigos:
            st.info("Crea un grupo y pasa el código a tus compañeros, o escribe el código que te pasaron.")
            return nombres, ocupadas
        actual = st.session_state.get("grupo")
        codigo = st.selectbox("Mis grupos", codigos, index=codigos.index(actual) if actual in codigos else 0)
        st.session_state["grupo"] = codigo
        st.markdown("Invita con este código:")
        st.code(codigo, language=None)
        for fila in nube.integrantes(proyecto(), sesion, codigo):
            quien = nombre_corto(fila["nombre"])
            if fila["horario"]:
                nombres.append(quien)
                ocupadas.append(franjas_ocupadas(fila["horario"]))
                st.write(f"✅ {quien}")
            else:
                st.write(f"⏳ {quien}: todavía no guarda su horario del semestre.")
        if not st.session_state.get("mi_horario"):
            st.warning("Aún no guardas tu horario del semestre: hazlo en «Cargar datos» o en «Horarios».")
        if st.button("Salir de este grupo", icon=":material/logout:"):
            nube.salir_del_grupo(proyecto(), sesion, codigo)
            st.session_state.pop("grupo", None)
            st.rerun()
    return nombres, ocupadas


def cargar_a_mano():
    """Un bloque por integrante para subir o marcar su horario. Devuelve (nombres, ocupadas)."""
    nombres, ocupadas = [], []
    HORAS = [f"{h:02d}:00" for h in range(7, 21)]
    opciones = ["Subir horario (PDF, foto o Excel)", "Marcar a mano"]
    if "mi_horario" in st.session_state:
        opciones.insert(0, "Usar mi horario del semestre")

    with panel("Integrantes del grupo", "grupo"):
        cantidad = st.number_input("¿Cuántos integrantes?", 2, 8, 2)
        columnas = st.columns(2)
        for i in range(cantidad):
            with columnas[i % 2].container(border=True):
                nombre = st.text_input("Nombre", f"Integrante {i + 1}", key=f"nombre_{i}")
                forma = st.radio("¿Cómo cargas su horario?", opciones, key=f"forma_{i}", horizontal=True)
                try:
                    if forma.startswith("Usar"):
                        libres = ocupadas_desde_horario(st.session_state["mi_horario"])
                    elif forma.startswith("Subir"):
                        archivo = st.file_uploader("Horario de la matrícula (PDF o foto) o Excel de la app",
                                                   type=["pdf", "png", "jpg", "jpeg", "xlsx"], key=f"archivo_{i}")
                        if archivo is None:
                            libres = None
                        elif not archivo.name.lower().endswith(".xlsx"):
                            libres = ocupadas_desde_pdf(archivo)
                        else:
                            libres = ocupadas_desde_excel(archivo)
                    else:
                        st.caption("Marca las horas en que tiene clase.")
                        vacia = pd.DataFrame(False, index=HORAS, columns=DIAS)
                        tabla = st.data_editor(vacia, key=f"tabla_{i}")
                        libres = ocupadas_desde_tabla(tabla)
                except Exception as error:
                    st.error(f"No se pudo leer el horario: {error}")
                    libres = None
                if libres is None:
                    st.caption("⏳ Falta cargar su horario.")
                else:
                    nombres.append(nombre)
                    ocupadas.append(libres)
    return nombres, ocupadas


origen = st.radio("¿De dónde salen los horarios?", ["Mi grupo (con código)", "Cargarlos a mano"], horizontal=True)
if origen.startswith("Mi grupo"):
    try:
        nombres, ocupadas = cargar_de_mi_grupo()
    except ValueError as error:
        st.error(str(error))
        st.stop()
else:
    nombres, ocupadas = cargar_a_mano()

if len(ocupadas) < 2:
    st.info("Se necesitan al menos 2 horarios para ver las horas libres.")
    st.stop()

with panel("Horas libres del grupo", "calendario"):
    st.caption("En cada casilla salen **los que están libres**. Cuanto más fuerte el color, más son. "
               "En blanco, todos tienen clase.")
    # Como en LettuceMeet: se marca a quiénes ver (al inicio, todos)
    ver_nombres, ver_ocupadas = [], []
    for i in range(len(nombres)):
        if st.checkbox(f"Ver a {nombres[i]}", value=True, key=f"ver_{i}"):
            ver_nombres.append(nombres[i])
            ver_ocupadas.append(ocupadas[i])
    if not ver_nombres:
        st.info("Marca al menos un integrante.")
        st.stop()

    cuantos, quienes = tabla_libres(ver_nombres, ver_ocupadas)
    figura = mapa_libres(cuantos, quienes, len(ver_nombres))
    st.pyplot(figura)
    plt.close(figura)

with panel("Cuándo están todos libres", "grupo"):
    minimo = st.slider("Duración mínima del bloque (minutos)", 30, 240, 60, step=30)
    bloques = bloques_libres(libres_comunes(ocupadas), minimo)
    if bloques:
        metricas([("grupo", "Integrantes", len(ocupadas), "con horario cargado"),
                  ("calendario", "Bloques libres en común", len(bloques), f"de al menos {minimo} min")])
        st.dataframe(pd.DataFrame(bloques, columns=["día", "desde", "hasta", "minutos"]), hide_index=True)
    else:
        st.warning("No hay ningún bloque en que todos estén libres con esa duración.")
