"""Módulo 2: qué cursos están aprobados, habilitados o bloqueados."""
from logica.utilidades import NOTA_APROBATORIA, normalizar


def cruzar_libreta(libreta, malla):
    """Devuelve (códigos de la malla aprobados, nombres de la libreta no encontrados).

    Se cruza por nombre porque la libreta y la malla usan códigos distintos.
    """
    # Diccionario: nombre normalizado -> código de la malla
    codigo_por_nombre = {normalizar(c.curso): c.codigo for c in malla.itertuples()}

    aprobados = set()
    no_encontrados = []
    for fila in libreta.itertuples():
        if fila.nota >= NOTA_APROBATORIA:
            nombre = normalizar(fila.curso)
            if nombre in codigo_por_nombre:
                aprobados.add(codigo_por_nombre[nombre])
            else:
                no_encontrados.append(fila.curso)
    return aprobados, no_encontrados


def lista_prerrequisitos(texto):
    """'2501101;2501102' -> {'2501101', '2501102'}"""
    return {codigo.strip() for codigo in texto.split(";") if codigo.strip()}


def sumar_creditos(malla, codigos, electivo=None):
    """Suma los créditos de esos cursos. electivo=True/False filtra por tipo."""
    cursos = malla[malla["codigo"].isin(codigos)]
    if electivo is not None:
        cursos = cursos[cursos["electivo"] == electivo]
    return int(cursos["creditos"].sum())


def estado_cursos(malla, aprobados):
    """Devuelve un diccionario código -> 'aprobado', 'habilitado' o 'bloqueado'."""
    creditos = sumar_creditos(malla, aprobados)
    estados = {}
    for curso in malla.itertuples():
        if curso.codigo in aprobados:
            estados[curso.codigo] = "aprobado"
        # <= entre conjuntos: ¿todos los prerrequisitos están en aprobados?
        elif (lista_prerrequisitos(curso.prerrequisitos) <= aprobados
              and creditos >= curso.creditos_requeridos):
            estados[curso.codigo] = "habilitado"
        else:
            estados[curso.codigo] = "bloqueado"
    return estados


def cursos_que_habilita(malla, codigo):
    """Devuelve los códigos de los cursos que piden este como prerrequisito."""
    return [c.codigo for c in malla.itertuples()
            if codigo in lista_prerrequisitos(c.prerrequisitos)]
