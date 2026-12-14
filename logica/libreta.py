"""Módulo 1: cálculos sobre la libreta de notas."""
import numpy as np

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
