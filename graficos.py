"""Todas las gráficas de la app, hechas con Matplotlib (y Seaborn para el mapa de calor).

Cada función recibe datos y devuelve una figura; la pantalla la muestra con st.pyplot.
"""
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from estilo import AZUL, DORADO, PALETA, TEXTO, bonito
from logica.utilidades import DIAS, minutos_a_hora

ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
GRIS = "#8A94A3"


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


def red_de_malla(malla, posiciones, aristas, estados, aprobados, colores, etiquetas, resaltado=None,
                 relacionados=None):
    """La malla como red: cada curso es un círculo (rombo si es electivo) y cada prerrequisito una línea."""
    figura, ejes = plt.subplots(figsize=(10, 9.5))
    for semestre in range(1, 11, 2):  # franjas alternas para separar los semestres
        ejes.axvspan(semestre - 0.5, semestre + 0.5, color="#F1F4F9", zorder=0)

    # Líneas: del prerrequisito al curso que habilita
    for previo, curso in aristas:
        if relacionados is None:
            color, ancho, alfa = ("#4E8F5A", 1.4, 0.55) if previo in aprobados else (GRIS, 0.9, 0.35)
        elif previo in relacionados and curso in relacionados:
            color, ancho, alfa = DORADO, 2.6, 1
        else:
            color, ancho, alfa = GRIS, 0.9, 0.1
        (x1, y1), (x2, y2) = posiciones[previo], posiciones[curso]
        ejes.plot([x1, x2], [y1, y2], color=color, linewidth=ancho, alpha=alfa, zorder=1)

    # Círculos: un grupo por estado, para que la leyenda explique los colores
    for estado, color in colores.items():
        cursos = malla[malla["codigo"].map(estados) == estado]
        for electivo, marca in ((False, "o"), (True, "D")):
            grupo = cursos[cursos["electivo"] == electivo]
            if grupo.empty:
                continue
            ejes.scatter([posiciones[c][0] for c in grupo["codigo"]], [posiciones[c][1] for c in grupo["codigo"]],
                         s=[(12 + 1.6 * cr) ** 2 / 2 for cr in grupo["creditos"]], marker=marca, color=color,
                         edgecolor="white", linewidth=1.5, zorder=3,
                         alpha=1 if relacionados is None else 0.9)
        for fila in cursos.itertuples():
            fuera = relacionados is not None and fila.codigo not in relacionados
            x, y = posiciones[fila.codigo]
            ejes.text(x, y - 0.42, "\n".join(textwrap.wrap(bonito(fila.curso), 15)[:4]), ha="center", va="top",
                      fontsize=7, color=TEXTO, alpha=0.25 if fuera else 1, zorder=4)

    ejes.set_xlim(0.5, 10.5)
    alturas = [y for _, y in posiciones.values()]
    ejes.set_ylim(min(alturas) - 1.3, max(alturas) + 0.7)
    ejes.xaxis.tick_top()
    ejes.set_xticks(range(1, 11), ROMANOS)
    ejes.set_yticks([])
    for borde in ejes.spines.values():
        borde.set_visible(False)
    ejes.tick_params(length=0)
    ejes.legend(handles=[Line2D([], [], marker="o", linestyle="", color=c, markersize=9, label=etiquetas[e])
                         for e, c in colores.items()], loc="lower center", bbox_to_anchor=(0.5, -0.05),
                ncol=3, frameon=False)
    figura.tight_layout()
    return figura
