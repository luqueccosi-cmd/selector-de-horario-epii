"""Todas las gráficas de la app, hechas con Matplotlib (y Seaborn para la cuadrícula de horas libres).

Cada función recibe datos y devuelve una figura; la pantalla la muestra con st.pyplot.
"""

import matplotlib.pyplot as plt
import seaborn as sns

from estilo import GUINDA, DORADO, PALETA, TEXTO


def preparar_estilo():
    """Colores y tipografía comunes a todas las figuras (se llama una vez desde app.py)."""
    plt.rcParams.update({
        "font.size": 9, "text.color": TEXTO, "axes.labelcolor": TEXTO, "axes.edgecolor": "#D6C9CB",
        "xtick.color": TEXTO, "ytick.color": TEXTO, "axes.spines.top": False, "axes.spines.right": False,
        "axes.prop_cycle": plt.cycler(color=PALETA), "figure.facecolor": "white", "axes.facecolor": "white"})


def grafico_notas(libreta, nota_minima):
    """Barras horizontales: una barra por curso, con una línea en la nota aprobatoria."""
    figura, ejes = plt.subplots(figsize=(9, max(2.6, 0.55 * len(libreta))))
    barras = ejes.barh(libreta["curso"], libreta["nota"], color=GUINDA)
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
    barras = ejes.bar(nombres, [p["promedio"] for p in periodos], color=GUINDA, width=0.5)
    ejes.bar_label(barras, padding=3, fontsize=8)
    ejes.set_ylim(0, 20)
    ejes.grid(axis="y", alpha=0.25)
    figura.tight_layout()
    return figura


def mapa_libres(cuantos, quienes, integrantes):
    """Cuadrícula de Seaborn: el color sale de `cuantos` y el texto de `quienes`."""
    figura, ejes = plt.subplots(figsize=(8, 6 + 2 * integrantes))  # más integrantes, filas más altas
    sns.heatmap(cuantos, ax=ejes, cmap=sns.light_palette(GUINDA, as_cmap=True), vmin=0, vmax=integrantes, annot=quienes, fmt="",
                linewidths=1, linecolor="lightgray", cbar=False)
    ejes.xaxis.tick_top()  # los días arriba
    ejes.tick_params(axis="y", rotation=0)  # las horas en horizontal
    return figura
