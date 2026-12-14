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
            # La libreta corta los nombres muy largos: buscamos el único curso que empieza así
            if nombre not in codigo_por_nombre and len(nombre) >= 30:
                parecidos = [n for n in codigo_por_nombre if n.startswith(nombre)]
                if len(parecidos) == 1:
                    nombre = parecidos[0]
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


def aristas_prerrequisitos(malla):
    """Devuelve la lista de flechas (prerrequisito, curso) de toda la malla."""
    return [(pre, c.codigo) for c in malla.itertuples()
            for pre in sorted(lista_prerrequisitos(c.prerrequisitos))]


def cadena_de_cursos(malla, codigo):
    """Devuelve (todos los cursos que hay que aprobar antes, todos los que este desbloquea).

    Sigue los prerrequisitos de los prerrequisitos, hasta el final.
    """
    previos = {c.codigo: lista_prerrequisitos(c.prerrequisitos) for c in malla.itertuples()}
    siguientes = {}
    for curso, pres in previos.items():
        for pre in pres:
            siguientes.setdefault(pre, set()).add(curso)

    def recorrer(inicio, mapa):
        visitados, pendientes = set(), [inicio]
        while pendientes:
            for vecino in mapa.get(pendientes.pop(), ()):
                if vecino not in visitados:
                    visitados.add(vecino)
                    pendientes.append(vecino)
        return visitados

    return recorrer(codigo, previos), recorrer(codigo, siguientes)


def posiciones_red(malla):
    """Devuelve un diccionario código -> (x, y) para dibujar la malla como red.

    x es el semestre. y ordena los cursos de cada columna cerca de sus prerrequisitos,
    para que se crucen menos líneas.
    """
    previos = {c.codigo: lista_prerrequisitos(c.prerrequisitos) for c in malla.itertuples()}
    posiciones = {}
    for semestre, cursos in malla.groupby("semestre", sort=True):
        codigos = list(cursos["codigo"])
        centro = (len(codigos) - 1) / 2
        deseado = {}
        for i, codigo in enumerate(codigos):
            ys = [posiciones[p][1] for p in previos[codigo] if p in posiciones]
            deseado[codigo] = sum(ys) / len(ys) if ys else centro - i  # sin prerrequisitos: orden original
        for rango, codigo in enumerate(sorted(codigos, key=lambda c: -deseado[c])):
            posiciones[codigo] = (int(semestre), centro - rango)
    return posiciones


def resumen_avance(malla, aprobados):
    """Devuelve un diccionario con los números del panel y los cursos que se pueden llevar."""
    estados = estado_cursos(malla, aprobados)
    habilitados = malla[malla["codigo"].map(estados) == "habilitado"]
    return {
        "creditos_aprobados": sumar_creditos(malla, aprobados),
        "obligatorios_total": int(malla.loc[~malla["electivo"], "creditos"].sum()),
        "obligatorios_hechos": sumar_creditos(malla, aprobados, electivo=False),
        "electivos_aprobados": sumar_creditos(malla, aprobados, electivo=True),
        "cursos_aprobados": len(aprobados),
        "habilitados": habilitados[["codigo", "curso", "creditos", "semestre"]].sort_values("semestre"),
    }
