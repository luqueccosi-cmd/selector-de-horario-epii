"""Módulo 4: generar horarios sin cruces."""
import itertools
from io import BytesIO

import openpyxl
from openpyxl.styles import Alignment, PatternFill

from logica.utilidades import DIAS, hora_a_minutos, minutos_a_hora, normalizar

LIMITE_COMBINACIONES = 200_000
COLORES = ["F4B183", "9DC3E6", "A9D18E", "FFD966", "C9A0DC", "F8CBAD", "8FD9D0", "D9D9D9"]


def hay_cruce(bloques_a, bloques_b):
    """Recibe dos listas de bloques (dia, inicio, fin, aula), con horas en minutos. ¿Algún bloque se pisa?"""
    for dia_a, inicio_a, fin_a, _ in bloques_a:
        for dia_b, inicio_b, fin_b, _ in bloques_b:
            # mismo día y cada uno empieza antes de que el otro termine
            if dia_a == dia_b and inicio_a < fin_b and inicio_b < fin_a:
                return True
    return False


def armar_grupos(plan, curso, docente=None):
    """Devuelve los grupos (A, B, C...) de un curso, cada uno con sus bloques de clase.

    curso es el nombre normalizado. Si se da docente, solo deja los grupos de ese docente.
    """
    filas = plan[plan["curso"].map(normalizar) == curso]
    grupos = []
    for (codigo, grupo), datos in filas.groupby(["codigo", "grupo"]):
        docente_grupo = datos["docente"].iloc[0]
        if docente and docente != docente_grupo:
            continue
        grupos.append({
            "curso": datos["curso"].iloc[0],
            "grupo": grupo,
            "docente": docente_grupo,
            "bloques": [(f.dia, hora_a_minutos(f.hora_inicio), hora_a_minutos(f.hora_fin), f.aula)
                        for f in datos.itertuples()],
        })
    return grupos


def contar_combinaciones(lista_grupos):
    """Cuántos horarios habría en total (producto del n.º de grupos de cada curso)."""
    total = 1
    for grupos in lista_grupos:
        total *= len(grupos)
    return total


def minutos_libres(horario):
    """Suma los huecos entre clases de cada día (las horas libres incómodas)."""
    por_dia = {}
    for grupo in horario:
        for dia, inicio, fin, _ in grupo["bloques"]:
            por_dia.setdefault(dia, []).append((inicio, fin))
    libres = 0
    for bloques in por_dia.values():
        bloques.sort()
        for (_, fin_anterior), (inicio_siguiente, _) in zip(bloques, bloques[1:]):
            libres += max(0, inicio_siguiente - fin_anterior)
    return libres


def cumple_preferencias(horario, dia_libre, hora_limite):
    """¿El horario respeta el día libre y la hora máxima (en minutos)?"""
    for grupo in horario:
        for dia, _, fin, _ in grupo["bloques"]:
            if dia == dia_libre or (hora_limite and fin > hora_limite):
                return False
    return True


def generar_horarios(lista_grupos, dia_libre=None, hora_limite=None, cantidad=20):
    """Prueba todas las combinaciones. Devuelve (probadas, válidas, mejores).

    Las mejores son las `cantidad` con menos minutos libres entre clases.
    """
    # Se calcula una sola vez qué pares de grupos de cursos distintos se cruzan
    cruzan = set()
    for i, j in itertools.combinations(range(len(lista_grupos)), 2):
        for a, grupo_a in enumerate(lista_grupos[i]):
            for b, grupo_b in enumerate(lista_grupos[j]):
                if hay_cruce(grupo_a["bloques"], grupo_b["bloques"]):
                    cruzan.add((i, a, j, b))

    probadas = 0
    validos = []
    posiciones = [range(len(grupos)) for grupos in lista_grupos]
    # product arma cada combinación posible: un grupo por curso
    for combinacion in itertools.product(*posiciones):
        probadas += 1
        if any((i, combinacion[i], j, combinacion[j]) in cruzan
               for i, j in itertools.combinations(range(len(combinacion)), 2)):
            continue
        horario = [lista_grupos[i][g] for i, g in enumerate(combinacion)]
        if cumple_preferencias(horario, dia_libre, hora_limite):
            validos.append(horario)

    validos.sort(key=minutos_libres)
    return probadas, len(validos), validos[:cantidad]


def horario_a_tabla(horario):
    """Convierte un horario en una lista de filas (para la gráfica y el Excel)."""
    return [{"curso": g["curso"], "grupo": g["grupo"], "docente": g["docente"], "aula": aula,
             "dia": dia, "inicio": minutos_a_hora(ini), "fin": minutos_a_hora(fin)}
            for g in horario for dia, ini, fin, aula in g["bloques"]]


def exportar_excel(horario):
    """Devuelve los bytes de un Excel con el horario semanal a colores (y una hoja de datos)."""
    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Horario"
    hoja.column_dimensions["A"].width = 8
    for i, dia in enumerate(DIAS):
        hoja.cell(row=1, column=2 + i, value=dia).alignment = Alignment(horizontal="center")
        hoja.column_dimensions[chr(66 + i)].width = 24

    inicio_dia = hora_a_minutos("07:00")
    fila_de = lambda minutos: 2 + (minutos - inicio_dia) // 10  # una fila cada 10 minutos
    for minutos in range(inicio_dia, hora_a_minutos("21:10"), 60):
        hoja.cell(row=fila_de(minutos), column=1, value=minutos_a_hora(minutos))

    colores = {}
    for grupo in horario:
        color = colores.setdefault(grupo["curso"], COLORES[len(colores) % len(COLORES)])
        for dia, ini, fin, aula in grupo["bloques"]:
            columna = 2 + DIAS.index(dia)
            primera, ultima = fila_de(ini), fila_de(fin) - 1
            hoja.merge_cells(start_row=primera, start_column=columna, end_row=ultima, end_column=columna)
            celda = hoja.cell(row=primera, column=columna,
                              value=f"{grupo['curso']} ({grupo['grupo']})\n{aula}")
            celda.fill = PatternFill("solid", fgColor=color)
            celda.alignment = Alignment(wrap_text=True, vertical="top")

    # Segunda hoja con una fila por clase: el módulo 5 la lee de aquí
    datos = libro.create_sheet("datos")
    datos.append(["curso", "grupo", "docente", "aula", "dia", "inicio", "fin"])
    for fila in horario_a_tabla(horario):
        datos.append(list(fila.values()))

    archivo = BytesIO()
    libro.save(archivo)
    return archivo.getvalue()
