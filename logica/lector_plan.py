"""Lee las mallas y el plan de funcionamiento y los devuelve como tablas (DataFrames)."""
import datetime

import openpyxl
import pandas as pd

from logica.utilidades import DIAS, detectar_malla, hora_a_minutos, quitar_tildes

RUTA_MALLAS = "datos/mallas/mallas_2017_2025.xlsx"

ORDINALES = ["PRIMER", "SEGUNDO", "TERCER", "CUARTO", "QUINTO",
             "SEXTO", "SETIMO", "OCTAVO", "NOVENO", "DECIMO"]

COLUMNAS = ["plan", "semestre", "codigo", "curso", "creditos", "grupo",
            "docente", "aula", "dia", "hora_inicio", "hora_fin", "faltan_lab"]


def leer_malla(anio, ruta=RUTA_MALLAS):
    """Recibe 2017 o 2025 y devuelve la tabla de cursos de esa malla."""
    malla = pd.read_excel(ruta, sheet_name=f"malla_{anio}",
                          dtype={"codigo": str, "prerrequisitos": str})
    malla["prerrequisitos"] = malla["prerrequisitos"].fillna("")
    return malla


def texto_celda(valor):
    """Convierte una celda de Excel a texto limpio."""
    return "" if valor is None else " ".join(str(valor).split())


def texto_hora(valor):
    """Devuelve la hora como 'HH:MM', o None si la celda no tiene una hora."""
    if isinstance(valor, (datetime.time, datetime.datetime)):
        return valor.strftime("%H:%M")
    return None


def ubicar_columnas(encabezado):
    """Recibe la fila de encabezados de un bloque y dice en qué columna está cada dato."""
    nombres = [quitar_tildes(texto_celda(v)) for v in encabezado]
    columnas = {}
    for i, nombre in enumerate(nombres):
        if nombre == "CODIGO":
            columnas["codigo"] = i
        elif nombre == "NOMBRE ASIGNATURA":
            columnas["curso"] = i
        elif nombre.startswith("CRED"):
            columnas["creditos"] = i
        elif nombre == "GRUPO":
            columnas["grupo"] = i
        elif "DOCENTE" in nombre:
            columnas["docente"] = i
        elif nombre == "TOTAL":
            columnas["horas_total"] = i
        elif nombre == "HL":
            columnas["horas_lab"] = i
    # Hay hasta dos juegos de Lunes-Viernes (aula principal y segundo ambiente)
    lunes = [i for i, nombre in enumerate(nombres) if nombre == "LUNES"]
    columnas["juegos"] = lunes
    return columnas


def numero_semestre(fila_titulo):
    """De 'TERCER AÑO/QUINTO SEMESTRE' devuelve 5 (0 si no lo reconoce)."""
    for valor in fila_titulo:
        texto = quitar_tildes(texto_celda(valor))
        if "/" in texto and "SEMESTRE" in texto:
            palabras = texto.split("/")[1].split()
            if palabras and palabras[0] in ORDINALES:
                return ORDINALES.index(palabras[0]) + 1
    return 0


def es_encabezado(fila):
    """Dice si la fila es la de encabezados de un bloque."""
    return any(quitar_tildes(texto_celda(v)) == "NOMBRE ASIGNATURA" for v in fila)


def numero(fila, columnas, nombre):
    """Lee una celda con un número de horas (0 si está vacía o no existe la columna)."""
    valor = fila[columnas[nombre]] if nombre in columnas else None
    return int(valor) if str(valor).isdigit() else 0


def horas_lab_sin_horario(clases, horas):
    """Horas de laboratorio que el plan declara para cada (codigo, grupo) pero no dice cuándo son.

    horas es un diccionario (codigo, grupo) -> [horas totales, horas de laboratorio].
    """
    programadas = {}
    # set() porque el plan a veces repite la misma clase
    for clave, dia, inicio, fin in {((c["codigo"], c["grupo"]), c["dia"], c["hora_inicio"], c["hora_fin"])
                                    for c in clases}:
        # cada hora académica dura 50 minutos
        programadas[clave] = programadas.get(clave, 0) + (hora_a_minutos(fin) - hora_a_minutos(inicio)) // 50
    return {clave: max(0, min(lab, total - programadas.get(clave, 0)))
            for clave, (total, lab) in horas.items()}


def buscar_hoja(libro):
    """Devuelve las filas de la hoja con más bloques (así se salta las hojas de guía)."""
    hojas = [list(hoja.iter_rows(values_only=True)) for hoja in libro.worksheets]
    filas = max(hojas, key=lambda filas: sum(es_encabezado(f) for f in filas))
    if not any(es_encabezado(f) for f in filas):
        raise ValueError("No es un plan de funcionamiento: no se encontró 'NOMBRE ASIGNATURA'.")
    return filas


def leer_plan(archivo):
    """Recibe el Excel del plan (ruta o archivo subido) y devuelve una fila por clase."""
    # data_only=True lee el resultado de las fórmulas y no la fórmula
    libro = openpyxl.load_workbook(archivo, data_only=True)
    filas = buscar_hoja(libro)

    clases = []
    horas = {}  # (codigo, grupo) -> [horas totales, horas de laboratorio]
    columnas = None
    semestre = 0
    principal = None  # datos de la última fila con código (el curso y grupo actual)
    for n, fila in enumerate(filas):
        # ¿Empieza un bloque nuevo? Volvemos a ubicar las columnas
        if es_encabezado(fila):
            columnas = ubicar_columnas(fila)
            semestre = numero_semestre(filas[n - 1]) or semestre
            principal = None
            continue
        if columnas is None or n + 1 >= len(filas):
            continue

        codigo = texto_celda(fila[columnas["codigo"]])
        if codigo.isdigit():
            principal = {"codigo": codigo, "curso": texto_celda(fila[columnas["curso"]]),
                         "creditos": fila[columnas["creditos"]],
                         "grupo": texto_celda(fila[columnas["grupo"]]),
                         "docente": texto_celda(fila[columnas["docente"]]) if "docente" in columnas else ""}
        # Sin código pero con "DE" (hora de inicio): son las horas de práctica o laboratorio
        # del curso de arriba, que el plan escribe en filas aparte
        elif principal is None or not any(texto_celda(fila[lunes - 1]) == "DE"
                                          for lunes in columnas["juegos"]):
            continue
        grupo = texto_celda(fila[columnas["grupo"]]) or principal["grupo"]
        # Sin docente en el plan: "Ingeniero de turno" + letra del grupo
        docente = ((texto_celda(fila[columnas["docente"]]) if "docente" in columnas else "") or principal["docente"]
                   or f"Ingeniero de turno {grupo}")
        declaradas = horas.setdefault((principal["codigo"], grupo), [0, 0])
        declaradas[0] = declaradas[0] or numero(fila, columnas, "horas_total")
        declaradas[1] += numero(fila, columnas, "horas_lab")
        fila_fin = filas[n + 1]  # la segunda fila del grupo tiene la hora de fin

        for lunes in columnas["juegos"]:
            aula = texto_celda(fila[lunes - 2]) or "SIN AULA"
            for posicion, dia in enumerate(DIAS):
                inicio = texto_hora(fila[lunes + posicion])
                fin = texto_hora(fila_fin[lunes + posicion])
                if inicio and fin and inicio < fin:
                    clases.append({
                        "plan": detectar_malla(principal["codigo"]),
                        "semestre": semestre,
                        "codigo": principal["codigo"],
                        "curso": principal["curso"],
                        "creditos": principal["creditos"],
                        "grupo": grupo,
                        "docente": docente,
                        "aula": aula,
                        "dia": dia,
                        "hora_inicio": inicio,
                        "hora_fin": fin,
                    })

    if not clases:
        raise ValueError("No se encontró ninguna clase con horario en el Excel.")
    faltan = horas_lab_sin_horario(clases, horas)
    for clase in clases:
        clase["faltan_lab"] = faltan[(clase["codigo"], clase["grupo"])]
    return pd.DataFrame(clases, columns=COLUMNAS).drop_duplicates(ignore_index=True)
