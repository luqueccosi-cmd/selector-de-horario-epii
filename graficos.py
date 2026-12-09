"""Todas las gráficas de la app, hechas con Matplotlib (y Seaborn para el mapa de calor).

Cada función recibe datos y devuelve una figura; la pantalla la muestra con st.pyplot.
"""
import textwrap
from datetime import datetime
from zoneinfo import ZoneInfo

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch, Rectangle

from estilo import AZUL, DORADO, PALETA, TEXTO, bonito
from logica.horarios import franjas_de_bloque
from logica.utilidades import DIAS, minutos_a_hora


def preparar_estilo():
    """Colores y tipografía comunes a todas las figuras (se llama una vez desde app.py)."""
    plt.rcParams.update({
        "font.size": 9, "text.color": TEXTO, "axes.labelcolor": TEXTO, "axes.edgecolor": "#CFC9BA",
        "xtick.color": TEXTO, "ytick.color": TEXTO, "axes.spines.top": False, "axes.spines.right": False,
        "axes.prop_cycle": plt.cycler(color=PALETA), "figure.facecolor": "white", "axes.facecolor": "white"})


def grafico_notas(libreta, nota_minima):
    """Barras horizontales: una barra por curso, con una línea en la nota aprobatoria."""
    figura, ejes = plt.subplots(figsize=(9, max(2.6, 0.55 * len(libreta))))
    barras = ejes.barh(libreta["curso"], libreta["nota"], color=AZUL)
    ejes.bar_label(barras, padding=3, fontsize=8)
    ejes.axvline(nota_minima, color=DORADO, linestyle=":", linewidth=2)
    ejes.text(nota_minima, -0.75, " Aprobatoria", color=DORADO, fontsize=8, va="bottom")
    ejes.set_xlim(0, 20)
    ejes.invert_yaxis()  # el primer curso arriba
    ejes.grid(axis="x", alpha=0.25)
    figura.tight_layout()
    return figura


def grafico_periodos(periodos):
    """Barras verticales con el promedio de cada periodo. `periodos` es una lista de diccionarios."""
    nombres = [p["periodo"] for p in periodos]
    figura, ejes = plt.subplots(figsize=(7, 3.2))
    barras = ejes.bar(nombres, [p["promedio"] for p in periodos], color=AZUL, width=0.5)
    ejes.bar_label(barras, padding=3, fontsize=8)
    ejes.set_ylim(0, 20)
    ejes.grid(axis="y", alpha=0.25)
    figura.tight_layout()
    return figura


def linea_de_tiempo(clases):
    """Horario semanal. `clases` es una lista de (dia, inicio_min, fin_min, curso, texto)."""
    cursos = list(dict.fromkeys(c[3] for c in clases))  # sin repetir, en orden
    colores = {curso: PALETA[i % len(PALETA)] for i, curso in enumerate(cursos)}
    figura, ejes = plt.subplots(figsize=(10, 3.6 + 0.25 * (len(cursos) // 3)))
    for dia, inicio, fin, curso, texto in clases:
        fila = DIAS.index(dia)
        ejes.barh(fila, fin - inicio, left=inicio, height=0.7, color=colores[curso], edgecolor="white")
        ejes.text((inicio + fin) / 2, fila, texto, ha="center", va="center", color="white", fontsize=8,
                  fontweight="bold")
    primera = min(c[1] for c in clases) // 60 * 60
    ultima = -(-max(c[2] for c in clases) // 60) * 60  # redondea hacia arriba a la hora
    ejes.set_xlim(primera, ultima)
    ejes.set_xticks(range(primera, ultima + 1, 60), [minutos_a_hora(m) for m in range(primera, ultima + 1, 60)])
    ejes.set_yticks(range(len(DIAS)), DIAS)
    ejes.invert_yaxis()  # lunes arriba
    ejes.grid(axis="x", alpha=0.25)
    ejes.legend(handles=[Patch(color=colores[c], label=bonito(c)) for c in cursos], loc="upper center",
                bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False, fontsize=8)
    figura.tight_layout()
    return figura


def mapa_de_calor(matriz, minutos, integrantes):
    """Mapa de calor con Seaborn. `matriz` tiene una fila por franja y una columna por día."""
    colores = LinearSegmentedColormap.from_list("crema_azul", ["#F4F1E8", AZUL])
    figura, ejes = plt.subplots(figsize=(7, 8.5))
    sns.heatmap(np.array(matriz), ax=ejes, cmap=colores, vmin=0, vmax=integrantes, linewidths=0,
                xticklabels=DIAS, yticklabels=6, cbar_kws={"label": "Integrantes libres", "shrink": 0.6, "ticks": range(integrantes + 1)})
    ejes.set_yticks(np.arange(0, len(minutos), 6) + 0.5, [minutos_a_hora(m) for m in minutos[::6]], rotation=0)
    ejes.xaxis.tick_top()
    ejes.tick_params(length=0)
    figura.tight_layout()
    return figura


def horario_matricula(horario, nombre="", escuela="INGENIERÍA INDUSTRIAL"):
    """Dibuja el horario igual que el de la matrícula: una fila por franja, una columna por día."""
    franjas = sorted({f for g in horario for _, ini, fin, _ in g["bloques"] for f in franjas_de_bloque(ini, fin)})

    # 1. pandas: la cuadrícula de datos (filas = franjas, columnas = días)
    grilla = pd.DataFrame("", index=[f"{minutos_a_hora(a)}/{minutos_a_hora(b)}" for a, b in franjas], columns=DIAS)
    alto, tapadas = {}, set()  # alto[(fila, dia)] = cuántas filas ocupa la clase
    for grupo in horario:
        for dia, ini, fin, aula in grupo["bloques"]:
            filas = [k for k, (a, b) in enumerate(franjas) if a >= ini and b <= fin]
            texto = "\n".join(textwrap.wrap(grupo["curso"], 14) + [f"({aula})", f"Grupo {grupo['grupo']}"])
            grilla.loc[grilla.index[filas[0]], dia] = texto
            alto[(filas[0], dia)] = len(filas)
            tapadas.update((k, dia) for k in filas[1:])

    # 2. Matplotlib: cada celda es un rectángulo; una clase de varias franjas es un rectángulo más alto
    ancho_hora, ancho_dia, tope = 1.4, 2.2, 2.4  # tope: altura de la cabecera (título, datos y días)
    ancho = ancho_hora + ancho_dia * len(DIAS)
    figura, ejes = plt.subplots(figsize=(8.5, 0.62 * (tope + len(franjas))))
    ejes.set_xlim(0, ancho)
    ejes.set_ylim(tope + len(franjas), 0)  # el eje y crece hacia abajo
    ejes.axis("off")

    fecha = datetime.now(ZoneInfo("America/Lima")).strftime("%Y/%m/%d")
    ejes.text(0, 0.35, "Horario Personalizado", fontsize=14, fontweight="bold", va="center", color="black")
    ejes.add_patch(Rectangle((0, 0.7), ancho, 0.7, fill=False, linewidth=2))
    ejes.text(0.1, 1.05, f"NOMBRE: {nombre or '—'}      ESCUELA: {escuela}      FECHA: {fecha}", fontsize=9, va="center", color="black")

    for j, dia in enumerate(DIAS):
        x = ancho_hora + j * ancho_dia
        ejes.add_patch(Rectangle((x, 1.6), ancho_dia, 0.8, fill=False, linewidth=1.3))
        ejes.text(x + ancho_dia / 2, 2.0, dia, ha="center", va="center", fontsize=10, fontweight="bold", color="black")
    for k, etiqueta in enumerate(grilla.index):
        y = tope + k
        ejes.add_patch(Rectangle((0, y), ancho_hora, 1, fill=False, linewidth=1.3))
        ejes.text(ancho_hora / 2, y + 0.5, etiqueta, ha="center", va="center", fontsize=9, fontweight="bold", color="black")
        for j, dia in enumerate(DIAS):
            if (k, dia) in tapadas:
                continue
            filas = alto.get((k, dia), 1)
            x = ancho_hora + j * ancho_dia
            ejes.add_patch(Rectangle((x, y), ancho_dia, filas, fill=False, linewidth=1.3))
            ejes.text(x + ancho_dia / 2, y + filas / 2, grilla.loc[etiqueta, dia], ha="center", va="center",
                      fontsize=9, fontweight="bold", linespacing=1.25, color="black")
    figura.tight_layout()
    return figura
