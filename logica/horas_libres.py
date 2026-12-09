"""Módulo 5: horas en que todos los integrantes del grupo están libres."""
import openpyxl

from logica.utilidades import DIAS, hora_a_minutos, minutos_a_hora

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
        for minuto in range(inicio, fin, PASO):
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


def cuantos_libres(lista_ocupadas):
    """Devuelve un diccionario (dia, minuto) -> n.º de integrantes libres en esa franja."""
    return {franja: sum(franja not in ocupadas for ocupadas in lista_ocupadas)
            for franja in todas_las_franjas()}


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
