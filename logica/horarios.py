"""Módulo 4: generar horarios sin cruces."""
import itertools
from datetime import datetime
from io import BytesIO
from zoneinfo import ZoneInfo

import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, Side

from logica.utilidades import DIAS, hora_a_minutos, minutos_a_hora, normalizar

LIMITE_COMBINACIONES = 200_000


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
        docente_grupo = datos["docente"].iloc[0]  # el de la primera fila (teoría)
        # el docente elegido puede ser el de teoría o el del laboratorio
        if docente and docente not in datos["docente"].values:
            continue
        grupos.append({
            "curso": datos["curso"].iloc[0],
            "grupo": grupo,
            "docente": docente_grupo,
            "faltan_lab": int(datos["faltan_lab"].iloc[0]),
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


def franjas_de_bloque(inicio, fin):
    """Parte un bloque en franjas de 50 minutos, como en la matrícula: (480, 580) -> [(480, 530), (530, 580)].
    Si sobran 10 minutos más una franja, hay un recreo de 10 minutos antes de la siguiente."""
    franjas, t = [], inicio
    while t < fin:
        franjas.append((t, min(t + 50, fin)))
        t = franjas[-1][1]
        if (fin - t) % 50 == 10:  # recreo
            t += 10
    return franjas


# Franjas de 50 minutos de la matrícula, igual que en el PDF del horario (con recreos de 10 minutos)
INICIOS_FRANJAS = ["07:00", "07:50", "08:50", "09:40", "10:40", "11:30", "12:20", "13:10",
                   "14:00", "14:50", "15:50", "16:40", "17:40", "18:30", "19:20", "20:10"]
FRANJAS_MATRICULA = [(hora_a_minutos(h), hora_a_minutos(h) + 50) for h in INICIOS_FRANJAS]


def grilla_horario(horario, con_aula=True):
    """Devuelve dos tablas de pandas (filas = franjas de la matrícula, columnas = días):
    `texto` con la clase escrita en su primera franja y `curso` con el nombre del curso en todas sus franjas."""
    etiquetas = [f"{minutos_a_hora(a)}/{minutos_a_hora(b)}" for a, b in FRANJAS_MATRICULA]
    texto = pd.DataFrame("", index=etiquetas, columns=DIAS)
    curso = pd.DataFrame("", index=etiquetas, columns=DIAS)
    for grupo in horario:
        for dia, ini, fin, aula in grupo["bloques"]:
            # la clase ocupa las franjas que se cruzan con [ini, fin)
            filas = [etiquetas[k] for k, (a, b) in enumerate(FRANJAS_MATRICULA) if a < fin and b > ini]
            if not filas:
                continue
            lugar = f" ({aula})" if con_aula else ""
            texto.loc[filas[0], dia] = f"{grupo['curso']}{lugar} · Grupo {grupo['grupo']}"
            curso.loc[filas, dia] = grupo["curso"]
    return texto, curso


def exportar_excel(horario, nombre="", cui="", dni="", escuela="INGENIERÍA INDUSTRIAL"):
    """Devuelve los bytes de un Excel con el horario igual al de la matrícula (y una hoja de datos)."""
    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Horario"
    fino = Side(style="thin")
    grueso = Side(style="medium")
    borde = Border(left=fino, right=fino, top=fino, bottom=fino)
    centrado = Alignment(horizontal="center", vertical="center", wrap_text=True)
    negrita = Font(bold=True, name="Arial", size=10)

    # Cabecera como la de la matrícula: C.U.I. y nombre / fecha y escuela (el DNI solo si lo escriben)
    hoja["A1"] = "Horario Personalizado"
    hoja["A1"].font = Font(bold=True, name="Arial", size=14)
    fecha = datetime.now(ZoneInfo("America/Lima")).strftime("%Y/%m/%d")
    datos_cabecera = [("A2", "C.U.I.:"), ("B2", cui), ("C2", "NOMBRE:"), ("D2", nombre),
                      ("A3", "FECHA:"), ("B3", fecha), ("C3", "ESCUELA:"), ("D3", escuela)]
    if dni:
        datos_cabecera += [("A4", "DNI:"), ("B4", dni)]
    for celda, valor in datos_cabecera:
        hoja[celda] = valor
        hoja[celda].font = negrita if celda[0] in "AC" else Font(name="Arial", size=10)
        hoja[celda].alignment = Alignment(horizontal="left")

    # Una fila por franja horaria que usa alguna clase
    franjas = sorted({f for g in horario for _, ini, fin, _ in g["bloques"] for f in franjas_de_bloque(ini, fin)})
    primera_fila = 7
    hoja.column_dimensions["A"].width = 14
    for i, dia in enumerate(DIAS):
        celda = hoja.cell(row=primera_fila - 1, column=2 + i, value=dia)
        celda.font, celda.alignment, celda.border = negrita, centrado, borde
        hoja.column_dimensions[chr(66 + i)].width = 26
    for k, (ini, fin) in enumerate(franjas):
        hoja.cell(row=primera_fila + k, column=1, value=f"{minutos_a_hora(ini)}/{minutos_a_hora(fin)}")
        hoja.row_dimensions[primera_fila + k].height = 34
        for columna in range(1, 2 + len(DIAS)):  # bordes en toda la tabla
            celda = hoja.cell(row=primera_fila + k, column=columna)
            celda.border = borde
            if columna == 1:
                celda.font, celda.alignment = negrita, centrado

    # Cada clase ocupa las franjas de su bloque, en una celda combinada
    for grupo in horario:
        for dia, ini, fin, aula in grupo["bloques"]:
            filas = [primera_fila + k for k, (f_ini, f_fin) in enumerate(franjas) if f_ini >= ini and f_fin <= fin]
            columna = 2 + DIAS.index(dia)
            hoja.merge_cells(start_row=filas[0], start_column=columna, end_row=filas[-1], end_column=columna)
            celda = hoja.cell(row=filas[0], column=columna,
                              value=f"{grupo['curso']}\n({aula}) Grupo {grupo['grupo']}")
            celda.font, celda.alignment = negrita, centrado
            for fila in filas:  # el borde exterior de la celda combinada
                hoja.cell(row=fila, column=columna).border = Border(
                    left=fino, right=fino, top=grueso if fila == filas[0] else None,
                    bottom=grueso if fila == filas[-1] else None)

    # Segunda hoja con una fila por clase: el módulo 5 la lee de aquí
    datos = libro.create_sheet("datos")
    datos.append(["curso", "grupo", "docente", "aula", "dia", "inicio", "fin"])
    for fila in horario_a_tabla(horario):
        datos.append(list(fila.values()))

    archivo = BytesIO()
    libro.save(archivo)
    return archivo.getvalue()
