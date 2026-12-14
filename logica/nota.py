"""Módulo 3: nota que falta para llegar a la meta."""


def calcular_nota_necesaria(evaluaciones, meta):
    """Recibe una lista de (peso %, nota o None) y la meta.

    Una sola evaluación debe tener nota None: es la que falta.
    Devuelve (nota necesaria, mensaje). Si hay un dato inválido lanza ValueError.
    """
    if not 0 <= meta <= 20:
        raise ValueError("La meta debe estar entre 0 y 20.")
    if abs(sum(peso for peso, _ in evaluaciones) - 100) > 0.01:
        raise ValueError("Los pesos deben sumar 100%.")

    faltantes = [peso for peso, nota in evaluaciones if nota is None]
    if len(faltantes) != 1:
        raise ValueError("Deja vacía la nota de una sola evaluación (la que falta).")
    for peso, nota in evaluaciones:
        if peso <= 0:
            raise ValueError("Cada peso debe ser mayor que 0.")
        if nota is not None and not 0 <= nota <= 20:
            raise ValueError("Las notas deben estar entre 0 y 20.")

    # Despeje: meta = (suma de nota x peso + falta x peso_falta) / 100
    acumulado = sum(peso * nota for peso, nota in evaluaciones if nota is not None)
    necesaria = (meta * 100 - acumulado) / faltantes[0]

    if necesaria > 20:
        return necesaria, f"No alcanza: necesitarías {necesaria:.2f}, y la nota máxima es 20."
    if necesaria <= 0:
        return 0, "Ya llegaste a la meta, aunque saques 0."  # no hay notas negativas
    return necesaria, f"Necesitas sacar {necesaria:.2f} para llegar a {meta}."
