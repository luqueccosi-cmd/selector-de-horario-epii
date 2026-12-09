"""Todas las gráficas de la app, hechas con Matplotlib (y Seaborn para el mapa de calor).

Cada función recibe datos y devuelve una figura; la pantalla la muestra con st.pyplot.
"""

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

from estilo import AZUL, DORADO, PALETA, TEXTO, bonito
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
