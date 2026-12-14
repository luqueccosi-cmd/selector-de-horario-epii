"""Módulo 1: cálculos sobre la libreta de notas."""
import numpy as np
import pandas as pd

from logica.utilidades import NOTA_APROBATORIA


def cursos_aprobados(libreta):
    """Recibe la libreta y devuelve solo los cursos con nota aprobatoria."""
    return libreta[libreta["nota"] >= NOTA_APROBATORIA]


def semestre_que_toca(libreta):
    """Devuelve el semestre (1 a 10) que sigue al último en el que aprobaste algún curso."""
    aprobados = cursos_aprobados(libreta)
    if aprobados.empty:
        return 1
    # la libreta da año y semestre del año: año 2, semestre 1 es el semestre 3
    ultimo = ((aprobados["anio"] - 1) * 2 + aprobados["semestre"]).max()
    return min(10, int(ultimo) + 1)


def calcular_promedio_ponderado(libreta):
    """Devuelve la suma de (nota x créditos) entre la suma de créditos."""
    if libreta["creditos"].sum() == 0:
        return 0
    # np.average con weights hace justo ese cálculo: promedio ponderado por créditos
    return np.average(libreta["nota"], weights=libreta["creditos"])


def creditos_aprobados(libreta):
    """Devuelve el total de créditos de los cursos aprobados."""
    return cursos_aprobados(libreta)["creditos"].sum()


def promedio_por_periodo(libreta):
    """Devuelve una tabla con el promedio ponderado de cada periodo (2025-A, 2025-B...)."""
    # groupby separa la libreta en un grupo por periodo
    filas = [{"periodo": periodo, "promedio": round(calcular_promedio_ponderado(grupo), 2)}
             for periodo, grupo in libreta.groupby("periodo")]
    return filas


def unir_libretas(guardada, nueva):
    """Junta lo ya guardado con una libreta nueva, para no perder semestres anteriores.

    Si un periodo viene en la libreta nueva, manda la nueva (así se corrigen notas).
    """
    if guardada is None:
        return nueva
    antiguas = guardada[~guardada["periodo"].isin(nueva["periodo"])]
    if antiguas.empty:
        return nueva
    return pd.concat([antiguas, nueva]).sort_values("periodo", kind="stable").reset_index(drop=True)


def resumen_por_periodo(libreta):
    """Recorrido semestre por semestre: cursos, créditos aprobados y promedios de cada periodo."""
    filas = []
    for periodo in sorted(libreta["periodo"].unique()):
        grupo = libreta[libreta["periodo"] == periodo]
        hasta_aqui = libreta[libreta["periodo"] <= periodo]  # para el promedio acumulado
        filas.append({"periodo": periodo, "cursos": len(grupo), "aprobados": len(cursos_aprobados(grupo)),
                      "créditos aprobados": creditos_aprobados(grupo),
                      "promedio": round(float(calcular_promedio_ponderado(grupo)), 2),
                      "promedio acumulado": round(float(calcular_promedio_ponderado(hasta_aqui)), 2)})
    return pd.DataFrame(filas)
