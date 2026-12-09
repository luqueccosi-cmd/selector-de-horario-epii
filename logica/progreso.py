"""Guardar y cargar el progreso del estudiante en un archivo .json.

Solo se guardan cursos y notas (no el nombre completo ni el DNI de la libreta).
"""
import json

import pandas as pd

VERSION = 1
COLUMNAS_LIBRETA = ["codigo", "curso", "anio", "semestre", "componente", "nota",
                    "condicion", "matricula", "creditos", "periodo"]


def a_texto(objeto):
    """Convierte números de numpy a números normales para poder escribirlos en JSON."""
    return objeto.item()


def crear_progreso(nombre, malla_anio, libreta, plan_archivo, mi_horario, simulados):
    """Recibe el estado de la sesión y devuelve el texto JSON para descargar.

    libreta: tabla o None. mi_horario: lista de grupos o None. simulados: {año: [códigos]}.
    """
    datos = {
        "version": VERSION,
        "nombre": nombre,
        "malla_anio": malla_anio,
        "libreta": None if libreta is None else libreta.to_dict("records"),
        "plan_archivo": plan_archivo,
        "mi_horario": mi_horario,  # las tuplas se escriben como listas
        "simulados": {str(anio): list(codigos) for anio, codigos in simulados.items()},
    }
    return json.dumps(datos, ensure_ascii=False, indent=1, default=a_texto)


def leer_progreso(texto):
    """Recibe el texto de un archivo de progreso y devuelve un diccionario listo para usar.

    Lanza ValueError con un mensaje claro si el archivo no es válido.
    """
    try:
        datos = json.loads(texto)
    except json.JSONDecodeError:
        raise ValueError("El archivo no es un progreso válido (no se pudo leer).")
    if not isinstance(datos, dict) or datos.get("version") != VERSION:
        raise ValueError("El archivo no es un progreso de esta app, o es de otra versión.")
    if datos.get("malla_anio") not in (2017, 2025):
        raise ValueError("El archivo no indica una malla válida (2017 o 2025).")

    libreta = None
    if datos.get("libreta"):
        libreta = pd.DataFrame(datos["libreta"])
        if not set(COLUMNAS_LIBRETA) <= set(libreta.columns):
            raise ValueError("Las notas del archivo están incompletas.")
        libreta = libreta[COLUMNAS_LIBRETA].astype({"anio": int, "semestre": int, "nota": int,
                                                    "matricula": int, "creditos": float})

    horario = None
    if datos.get("mi_horario"):
        horario = []
        for grupo in datos["mi_horario"]:
            # los bloques vuelven a ser tuplas (dia, inicio, fin, aula)
            grupo["bloques"] = [tuple(bloque) for bloque in grupo["bloques"]]
            horario.append(grupo)

    return {
        "nombre": str(datos.get("nombre") or ""),
        "malla_anio": datos["malla_anio"],
        "libreta": libreta,
        "plan_archivo": datos.get("plan_archivo"),
        "mi_horario": horario,
        "simulados": {int(anio): list(codigos) for anio, codigos in datos.get("simulados", {}).items()},
    }
