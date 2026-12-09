"""Módulo 6: aulas sin clase en un día y hora."""
from logica.horas_libres import FIN_DIA, INICIO_DIA, PASO, franjas_ocupadas
from logica.utilidades import hora_a_minutos


def tabla_ocupacion(plan):
    """Devuelve un diccionario aula -> conjunto de franjas (dia, minuto) con clase.

    Ignora las clases sin aula en el plan.
    """
    ocupacion = {}
    for aula, clases in plan[plan["aula"] != "SIN AULA"].groupby("aula"):
        ocupacion[aula] = franjas_ocupadas(
            [(c.dia, hora_a_minutos(c.hora_inicio), hora_a_minutos(c.hora_fin))
             for c in clases.itertuples()])
    return ocupacion


def aulas_libres(plan, dia, minuto, duracion=PASO):
    """Devuelve [(aula, minuto hasta el que sigue libre)] para las aulas sin clase en ese momento.

    El aula debe estar libre durante toda la `duracion` (minutos) desde `minuto`.
    """
    if not INICIO_DIA <= minuto < FIN_DIA:
        raise ValueError("Elige una hora entre 07:00 y 21:00.")
    libres = []
    for aula, ocupadas in tabla_ocupacion(plan).items():
        hasta = minuto
        # avanza franja por franja hasta toparse con una clase o con el fin del día
        while hasta < FIN_DIA and (dia, hasta) not in ocupadas:
            hasta += PASO
        if hasta - minuto >= duracion:
            libres.append((aula, hasta))
    return sorted(libres, key=lambda par: (-par[1], par[0]))


def horario_aula(plan, aula):
    """Devuelve las clases de un aula (curso, grupo, docente, dia, inicio, fin)."""
    return plan[plan["aula"] == aula][["curso", "grupo", "docente", "dia", "hora_inicio", "hora_fin"]]
