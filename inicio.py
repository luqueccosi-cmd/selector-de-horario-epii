"""Cargar datos: libreta, malla, plan de funcionamiento y horario del semestre."""
from pathlib import Path

import streamlit as st

from cuenta import borrar_mis_datos
from estilo import encabezado, metricas, mostrar_horario, panel
from logica.horas_libres import horario_desde_pdf
from logica.lector_libreta import leer_datos_estudiante, leer_libreta
from logica.lector_plan import leer_malla, leer_plan
from logica.libreta import unir_libretas
from logica.utilidades import detectar_malla, nombre_corto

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
           "Sube tu libreta, elige tu malla y el plan del semestre. Tu avance se guarda solo en tu cuenta.")

# --- 1. Libreta ---
with panel("1. Tu libreta de notas", "libro"):
    st.caption("El PDF no se guarda; tus notas sí, en tu cuenta. Tu C.U.I., nombre y DNI salen de la libreta "
               "para la cabecera del horario que descargues y no se guardan.")
    st.caption("Cada semestre sube tu libreta más reciente: los semestres que ya estaban guardados no se pierden. "
               "Tu recorrido está en «Mi libreta».")
    pdf = st.file_uploader("Sube tu libreta (PDF)", type="pdf", key=f"w_libreta_{estado.get('libreta_version', 0)}")
    if pdf and estado.get("libreta_marca") != (pdf.name, pdf.size):
        try:
            estado["libreta"] = unir_libretas(estado.get("libreta"), leer_libreta(pdf))
            estado["datos_estudiante"] = leer_datos_estudiante(pdf)
            estado["libreta_marca"] = (pdf.name, pdf.size)
            # una libreta nueva decide la malla; luego la persona puede corregirla
            estado["malla_anio"] = estado["w_malla"] = detectar_malla(estado["libreta"]["codigo"].iloc[0]) or 2025
        except Exception as error:  # un PDF equivocado no borra lo que ya estaba
            st.error(f"No se pudo leer la libreta: {error}")
    libreta = estado.get("libreta")
    if libreta is not None:
        st.success(f"{len(libreta)} cursos guardados, de {libreta['periodo'].nunique()} semestre(s).")
        st.dataframe(libreta, hide_index=True)
        if st.button("Borrar mis notas guardadas", icon=":material/delete:",
                     help="Úsalo si subiste una libreta que no era la tuya."):
            for clave in ("libreta", "libreta_marca", "datos_estudiante"):
                estado.pop(clave, None)
            estado["libreta_version"] = estado.get("libreta_version", 0) + 1
            st.rerun()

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

# --- 4. Horario del semestre ---
with panel("4. Mi horario de este semestre", "calendario"):
    st.caption("Guárdalo una vez y se usa en el Inicio, en «Horas libres» y en tu grupo. Sube el PDF de tu "
               "matrícula (también sirve una foto o captura), o ármalo en «Horarios» y pulsa «Guardar como mi horario del semestre». "
               "¿Te equivocaste? Elige otro: el nuevo reemplaza al anterior.")
    # la llave cambia al quitar el horario, para vaciar el cargador y poder subir el mismo PDF
    matricula = st.file_uploader("Horario de la matrícula (PDF o foto)", type=["pdf", "png", "jpg", "jpeg"],
                                 key=f"w_matricula_{estado.get('matricula_version', 0)}")
    if matricula is None:
        estado.pop("matricula_marca", None)  # permite volver a elegir el mismo PDF
    elif estado.get("matricula_marca") != (matricula.name, matricula.size):
        try:
            estado["mi_horario"] = horario_desde_pdf(matricula)
            estado["matricula_marca"] = (matricula.name, matricula.size)
        except Exception as error:
            st.error(f"No se pudo leer el horario: {error}")
    if estado.get("mi_horario"):
        st.success("Horario del semestre guardado.")
        mostrar_horario(estado["mi_horario"])
        if st.button("Quitar mi horario", icon=":material/close:"):
            estado.pop("mi_horario")
            estado.pop("matricula_marca", None)
            estado["matricula_version"] = estado.get("matricula_version", 0) + 1
            st.rerun()

# --- Mi cuenta ---
with panel("Mi cuenta", "lista"):
    actual = nombre_corto(estado.get("nombre", ""))
    apodo = st.text_input("¿Cómo quieres que te llame la app?", actual, max_chars=20).strip()
    if apodo and apodo != actual:
        estado["nombre"] = apodo
    st.caption("Tu avance se guarda solo. Si quieres, puedes borrar de la nube tus notas, tu horario y tus grupos.")
    if st.button("Borrar mis datos de la nube y salir", icon=":material/delete:"):
        try:
            borrar_mis_datos()
        except ValueError as error:
            st.error(str(error))

# --- Resumen ---
plan = estado.get("plan")
metricas([
    ("capas", f"Cursos de la malla {anio}", len(estado["malla"]), ""),
    ("calendario", "Cursos con horario", plan["codigo"].nunique() if plan is not None else "–", ""),
    ("puerta", "Aulas conocidas",
     plan.loc[plan["aula"] != "SIN AULA", "aula"].nunique() if plan is not None else "–", ""),
])
