"""Módulo 3: nota que falta para llegar a la meta, con recomendaciones."""


def calcular_nota_necesaria(evaluaciones, meta):
    """Recibe una lista de (peso %, nota o None) y la meta.

    Las evaluaciones con nota None son las que faltan (una o más): se calcula la nota
    que habría que sacar en todas ellas por igual.
    Devuelve (nota necesaria, mensaje). Si hay un dato inválido lanza ValueError.
    """
    if not 0 <= meta <= 20:
        raise ValueError("La meta debe estar entre 0 y 20.")
    if abs(sum(peso for peso, _ in evaluaciones) - 100) > 0.01:
        raise ValueError("Los pesos deben sumar 100%.")
    for peso, nota in evaluaciones:
        if peso <= 0:
            raise ValueError("Cada peso debe ser mayor que 0.")
        if nota is not None and not 0 <= nota <= 20:
            raise ValueError("Las notas deben estar entre 0 y 20.")
    faltantes = [peso for peso, nota in evaluaciones if nota is None]
    if not faltantes:
        raise ValueError("Deja vacía la nota de las evaluaciones que te faltan.")

    # Despeje: meta = (suma de nota x peso + falta x pesos_que_faltan) / 100
    acumulado = sum(peso * nota for peso, nota in evaluaciones if nota is not None)
    necesaria = (meta * 100 - acumulado) / sum(faltantes)

    donde = "en cada una de las que faltan" if len(faltantes) > 1 else "en la que falta"
    if necesaria > 20:
        maxima = (acumulado + 20 * sum(faltantes)) / 100
        return necesaria, (f"No alcanza: necesitarías {necesaria:.2f} y la nota máxima es 20. "
                           f"Lo máximo que puedes lograr es {maxima:.2f}.")
    if necesaria <= 0:
        return 0, "Ya llegaste a la meta, aunque saques 0."  # no hay notas negativas
    return necesaria, f"Necesitas sacar {necesaria:.2f} {donde} para llegar a {meta}."


def combinaciones(evaluaciones, meta):
    """Cuando faltan dos: si en la primera sacas x, cuánto necesitas en la segunda.

    Devuelve [(x, nota necesaria en la segunda)] solo con los casos posibles (hasta 20).
    """
    peso_1, peso_2 = [peso for peso, nota in evaluaciones if nota is None]
    acumulado = sum(peso * nota for peso, nota in evaluaciones if nota is not None)
    filas = []
    for x in (8, 10, 12, 14, 16, 18, 20):
        segunda = max(0, (meta * 100 - acumulado - peso_1 * x) / peso_2)
        if segunda <= 20:
            filas.append((x, round(segunda, 2)))
    return filas


def recomendaciones(necesaria):
    """Según lo difícil que sea la nota, devuelve (mensaje de ánimo, lista de consejos)."""
    if necesaria > 20:
        return ("No te rindas: este intento enseña para el siguiente.",
                ["Habla con tu docente: pregunta por sustitutorio, rezagado o trabajos que sumen.",
                 "Baja la meta y revisa si aún puedes aprobar.",
                 "Prioriza los otros cursos para que este no te arrastre."])
    if necesaria > 16:
        return ("¡Tú puedes! Es un reto grande, pero se logra con un buen plan.",
                ["Estudia todos los días en bloques de 50 minutos con descansos de 10.",
                 "Resuelve exámenes y prácticas de semestres pasados.",
                 "Lleva tus dudas a la asesoría del docente antes del examen.",
                 "Estudia en grupo: busca un hueco común en «Horas libres»."])
    if necesaria > 13:
        return ("¡Tú puedes! Con constancia lo consigues.",
                ["Arma un calendario de repaso desde hoy, un tema por día.",
                 "Practica con ejercicios en lugar de solo leer.",
                 "Explica los temas a un compañero: así ves lo que te falta."])
    if necesaria > 0:
        return ("¡Vas muy bien! Ya falta poco.",
                ["Repasa los temas de la unidad y tus errores anteriores.",
                 "No descuides las notas continuas: suman y son las más fáciles.",
                 "Duerme bien la noche antes del examen."])
    return ("¡Felicidades! Ya aseguraste tu meta.",
            ["Ponte una meta más alta para subir tu promedio.",
             "Ayuda a un compañero: repasar también te sirve."])
