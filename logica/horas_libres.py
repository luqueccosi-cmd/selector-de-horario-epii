"""Módulo 5: horas en que todos los integrantes del grupo están libres."""
import difflib
import io
import re
from functools import lru_cache
from pathlib import Path

import openpyxl
import pandas as pd
import pdfplumber

from logica.horarios import FRANJAS_MATRICULA
from logica.ocr_horario import celdas_desde_imagen, imagen_desde_bytes
from logica.utilidades import DIAS, hora_a_minutos, minutos_a_hora, quitar_tildes

PASO = 10                         # cada franja dura 10 minutos
INICIO_DIA = hora_a_minutos("07:00")
FIN_DIA = hora_a_minutos("21:10")


def todas_las_franjas():
    """Devuelve el conjunto de todas las franjas de la semana: {(dia, minuto de inicio), ...}."""
    return {(dia, minuto) for dia in DIAS for minuto in range(INICIO_DIA, FIN_DIA, PASO)}


def franjas_ocupadas(clases):
    """Recibe clases (dia, inicio, fin) en minutos y devuelve el conjunto de franjas ocupadas."""
    ocupadas = set()
    for dia, inicio, fin in clases:
        for minuto in range(max(inicio, 0), min(fin, 24 * 60), PASO):  # nunca más de un día
            ocupadas.add((dia, minuto))
    return ocupadas


def ocupadas_desde_horario(horario):
    """Convierte un horario del módulo 4 (lista de grupos con bloques) en franjas ocupadas."""
    return franjas_ocupadas([(dia, ini, fin) for g in horario for dia, ini, fin, _ in g["bloques"]])


def ocupadas_desde_excel(archivo):
    """Lee el Excel que exporta el módulo 4 (hoja 'datos') y devuelve las franjas ocupadas."""
    libro = openpyxl.load_workbook(archivo, data_only=True)
    if "datos" not in libro.sheetnames:
        raise ValueError("Este Excel no es un horario exportado por la app (falta la hoja 'datos').")
    clases = []
    for dia, inicio, fin in libro["datos"].iter_rows(min_row=2, min_col=5, max_col=7, values_only=True):
        if dia in DIAS:
            clases.append((dia, hora_a_minutos(inicio), hora_a_minutos(fin)))
    return franjas_ocupadas(clases)


def celdas_desde_pdf(archivo):
    """Lee el horario de la matrícula (PDF, foto o PDF hecho de una foto): [(dia, inicio, fin, texto de la celda)].

    Si el PDF trae texto y tabla se leen directo; si es una foto, se lee con OCR (ocr_horario.py).
    No lee el nombre, el C.U.I. ni el DNI.
    """
    if isinstance(archivo, (str, Path)):
        datos = Path(archivo).read_bytes()
    else:
        datos = archivo.getvalue() if hasattr(archivo, "getvalue") else archivo.read()
    return list(_leer_horario(datos))


@lru_cache(maxsize=16)  # Streamlit repite el código en cada clic: así el OCR no se vuelve a hacer
def _leer_horario(datos):
    try:
        if datos[:4] != b"%PDF":
            raise ValueError("es una imagen")
        return tuple(_celdas_de_tabla(io.BytesIO(datos)))
    except Exception:  # sin tabla (foto) o sin texto: se lee la imagen con OCR
        return tuple(celdas_desde_imagen(imagen_desde_bytes(datos)))


def _celdas_de_tabla(archivo):
    """PDF con texto: cada clase es una celda de la tabla y su altura dice cuántas franjas ocupa."""
    with pdfplumber.open(archivo) as pdf:
        pagina = pdf.pages[0]
        tablas = pagina.find_tables()
        if not tablas:
            raise ValueError("No se encontró la tabla del horario en el PDF.")
        celdas = tablas[0].cells  # cada celda es (x0, arriba, x1, abajo)
        textos = {celda: (pagina.crop(celda).extract_text() or "").strip() for celda in celdas}

    nombre_de_dia = {quitar_tildes(d).upper(): d for d in DIAS}
    primera_columna = min(c[0] for c in celdas)
    dias_por_x, franjas, debajo_de_dias = {}, [], 0
    for celda, texto in textos.items():
        dia = nombre_de_dia.get(quitar_tildes(texto).upper())
        horas = re.fullmatch(r"(\d\d:\d\d)/(\d\d:\d\d)", texto)
        if dia:
            dias_por_x[round(celda[0])] = dia
            debajo_de_dias = max(debajo_de_dias, celda[3])
        elif horas and celda[0] == primera_columna:
            franjas.append((celda[1], celda[3], hora_a_minutos(horas[1]), hora_a_minutos(horas[2])))
    if not dias_por_x or not franjas:
        raise ValueError("Este PDF no parece un horario de la matrícula.")

    clases = []
    for celda, texto in textos.items():
        dia = dias_por_x.get(round(celda[0]))
        if not dia or not texto or celda[1] < debajo_de_dias - 1:
            continue
        # las franjas de la tabla que caen dentro de esta celda
        dentro = [f for f in franjas if f[0] >= celda[1] - 2 and f[1] <= celda[3] + 2]
        if dentro:
            clases.append((dia, min(f[2] for f in dentro), max(f[3] for f in dentro), texto))
    return clases


def clases_desde_pdf(archivo):
    """Solo las horas de cada clase del PDF: [(dia, inicio, fin)] en minutos."""
    return [(dia, inicio, fin) for dia, inicio, fin, _ in celdas_desde_pdf(archivo)]


def _clave_parecida(curso, letra, grupos):
    """Si el OCR escribió casi igual un curso ya visto (sin tilde, una palabra menos), usa su misma clave."""
    limpio = re.sub(r"[^A-Z0-9 ]", "", quitar_tildes(curso).upper())
    for otro, otra_letra in grupos:
        if otra_letra == letra and difflib.SequenceMatcher(None, limpio, otro).ratio() >= 0.8:
            return (otro, otra_letra)
    return (limpio, letra)


def horario_desde_pdf(archivo):
    """Convierte el PDF de la matrícula en un horario como los del módulo 4 (cursos con sus bloques)."""
    grupos = {}
    for dia, inicio, fin, texto in celdas_desde_pdf(archivo):
        texto = " ".join(texto.split())  # la celda trae el nombre partido en varias líneas
        partes = re.fullmatch(r"(.*?)\s*\((.*)\)\s*Grupo\s+(\w+)", texto)
        curso, aula, letra = partes.groups() if partes else (texto, "SIN AULA", "")
        clave = _clave_parecida(curso, letra, grupos)
        grupo = grupos.setdefault(clave, {"curso": curso, "grupo": letra, "docente": "", "bloques": []})
        grupo["bloques"].append((dia, inicio, fin, aula))
    return list(grupos.values())


def ocupadas_desde_pdf(archivo):
    """Franjas ocupadas según el PDF del horario de la matrícula."""
    return franjas_ocupadas(clases_desde_pdf(archivo))


def ocupadas_desde_tabla(tabla):
    """Recibe la tabla marcada a mano (filas = horas 'HH:MM', columnas = días, True = ocupado)."""
    clases = []
    for hora, fila in tabla.iterrows():
        for dia in DIAS:
            if fila[dia]:
                inicio = hora_a_minutos(hora)
                clases.append((dia, inicio, inicio + 60))
    return franjas_ocupadas(clases)


def libres_comunes(lista_ocupadas):
    """Recibe un conjunto de franjas ocupadas por integrante y devuelve las libres de todos."""
    todas = todas_las_franjas()
    # libres de cada uno = todas - ocupadas ; comunes = intersección (&) de todos
    libres = [todas - ocupadas for ocupadas in lista_ocupadas]
    comunes = todas
    for conjunto in libres:
        comunes = comunes & conjunto
    return comunes


def esta_libre(ocupadas, dia, inicio, fin):
    """¿La persona no tiene clase en ningún minuto de esa franja?"""
    for minuto in range(inicio, fin, PASO):
        if (dia, minuto) in ocupadas:
            return False
    return True


def tabla_libres(nombres, lista_ocupadas):
    """Devuelve dos tablas (filas = horas, columnas = días): cuántos están libres y quiénes."""
    horas = []
    cuantos = {dia: [] for dia in DIAS}
    quienes = {dia: [] for dia in DIAS}
    for inicio, fin in FRANJAS_MATRICULA:
        horas.append(f"{minutos_a_hora(inicio)}/{minutos_a_hora(fin)}")
        for dia in DIAS:
            libres = []
            for nombre, ocupadas in zip(nombres, lista_ocupadas):
                if esta_libre(ocupadas, dia, inicio, fin):
                    libres.append(nombre)
            cuantos[dia].append(len(libres))
            quienes[dia].append("\n".join(libres))  # un nombre debajo de otro
    return pd.DataFrame(cuantos, index=horas), pd.DataFrame(quienes, index=horas)


def bloques_libres(franjas, minimo=0):
    """Une franjas seguidas en bloques (dia, 'HH:MM', 'HH:MM', minutos) de al menos `minimo` min."""
    bloques = []
    for dia in DIAS:
        minutos = sorted(m for d, m in franjas if d == dia)
        inicio = anterior = None
        for minuto in minutos + [None]:
            if inicio is not None and (minuto is None or minuto != anterior + PASO):
                duracion = anterior + PASO - inicio
                if duracion >= minimo:
                    bloques.append((dia, minutos_a_hora(inicio), minutos_a_hora(anterior + PASO), duracion))
                inicio = None
            if minuto is not None:
                if inicio is None:
                    inicio = minuto
                anterior = minuto
    return bloques
