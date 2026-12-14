"""Cargar datos: libreta, malla, plan de funcionamiento y guardado del progreso."""
from pathlib import Path

import streamlit as st

from estilo import encabezado, metricas, panel
from logica.lector_libreta import leer_datos_estudiante, leer_libreta
from logica.lector_plan import leer_malla, leer_plan
from logica.progreso import crear_progreso, leer_progreso
from logica.utilidades import detectar_malla

RUTA_PLANES = Path("datos/planes_funcionamiento")
planes = sorted(RUTA_PLANES.glob("*.xlsx"), reverse=True)
estado = st.session_state


@st.cache_data
def plan_desde_ruta(ruta, version):
    """Lee un plan de funcionamiento del disco una sola vez.

    version cambia si cambia el Excel o el lector: así no se queda guardado un plan leído a la antigua.
    """
    return leer_plan(ruta)


encabezado("PRIMEROS PASOS", "Cargar datos",
           "Sube tu libreta, elige tu malla y el plan del semestre. Después puedes guardar tu progreso.")

# --- Retomar un progreso guardado ---
with panel("Retomar mi progreso guardado", "subir"):
    archivo = st.file_uploader("Archivo de progreso (.json)", type="json", key="w_progreso")
    if archivo and estado.get("progreso_aplicado") != (archivo.name, archivo.size):
        try:
            progreso = leer_progreso(archivo.getvalue().decode("utf-8"))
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
            estado["progreso_aplicado"] = (archivo.name, archivo.size)
            st.success("Progreso cargado.")
        except Exception as error:
            st.error(f"No se pudo cargar el progreso: {error}")

# st.text_input con key: el valor guardado vuelve a mostrarse al regresar a la página
with panel("Tu nombre", "grupo"):
    nombre = st.text_input("Para el saludo del Inicio (opcional)", value=estado.get("nombre", ""), key="w_nombre")
    estado["nombre"] = nombre.strip()

# --- 1. Libreta ---
with panel("1. Tu libreta de notas", "libro"):
    st.caption("Se procesa solo en memoria y no se guarda. Tu C.U.I., nombre y DNI salen de la libreta "
               "para la cabecera del horario que descargues.")
    pdf = st.file_uploader("Sube tu libreta (PDF)", type="pdf", key="w_libreta")
    if pdf and estado.get("libreta_marca") != (pdf.name, pdf.size):
        try:
            estado["libreta"] = leer_libreta(pdf)
            estado["datos_estudiante"] = leer_datos_estudiante(pdf)
            estado["libreta_marca"] = (pdf.name, pdf.size)
            # una libreta nueva decide la malla; luego la persona puede corregirla
            estado["malla_anio"] = estado["w_malla"] = detectar_malla(estado["libreta"]["codigo"].iloc[0]) or 2025
        except Exception as error:
            estado.pop("libreta", None)
            estado.pop("datos_estudiante", None)
            st.error(f"No se pudo leer la libreta: {error}")
    libreta = estado.get("libreta")
    if libreta is not None:
        st.success(f"{len(libreta)} cursos leídos.")
        st.dataframe(libreta, hide_index=True)

# --- 2. Malla ---
with panel("2. Tu malla", "capas"):
    anios = [2025, 2017]
    anio = st.selectbox("Corrige la malla si no es la tuya", anios,
                        index=anios.index(estado.get("malla_anio", 2025)), key="w_malla")
    estado["malla_anio"] = anio
    estado["malla"] = leer_malla(anio)

# --- 3. Plan de funcionamiento ---
with panel("3. Plan de funcionamiento", "calendario"):
    actual = estado.get("plan_archivo")
    indice = next((i for i, ruta in enumerate(planes) if ruta.name == actual), 0)
    elegido = st.selectbox("Semestre", planes, index=indice, format_func=lambda ruta: ruta.stem, key="w_plan")
    propio = st.file_uploader("O sube otro plan (Excel)", type="xlsx", key="w_plan_propio")
    try:
        if propio:
            estado["plan"] = leer_plan(propio)
        else:
            version = (elegido.stat().st_mtime, Path("logica/lector_plan.py").stat().st_mtime)
            estado["plan"] = plan_desde_ruta(elegido, version)
        estado["plan_archivo"] = None if propio else elegido.name
    except Exception as error:
        estado.pop("plan", None)
        st.error(f"No se pudo leer el plan de funcionamiento: {error}")

# --- 4. Guardar ---
with panel("4. Guardar mi progreso", "bajar"):
    st.caption("Se descarga un archivo a tu computadora (notas, malla y horario elegido). "
               "No se envía a ningún servidor. Guárdalo y cárgalo la próxima vez.")
    contenido = crear_progreso(
        estado.get("nombre", ""), estado["malla_anio"], estado.get("libreta"), estado.get("plan_archivo"),
        estado.get("mi_horario"), {a: estado.get(f"simulados_{a}", []) for a in (2017, 2025)})
    st.download_button("Guardar mi progreso", contenido, "mi_progreso_epii.json", "application/json",
                       type="primary", icon=":material/download:")

# --- Resumen ---
plan = estado.get("plan")
metricas([
    ("capas", f"Cursos de la malla {anio}", len(estado["malla"]), ""),
    ("calendario", "Cursos con horario", plan["codigo"].nunique() if plan is not None else "–", ""),
    ("puerta", "Aulas conocidas",
     plan.loc[plan["aula"] != "SIN AULA", "aula"].nunique() if plan is not None else "–", ""),
])
