"""Funciones pequeñas que usan todos los módulos."""
import re
import unicodedata

# Por confirmar en el reglamento de la UNSA
NOTA_APROBATORIA = 10.5

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

ROMANOS = {"I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6"}


def quitar_tildes(texto):
    """Recibe un texto y lo devuelve en mayúsculas, sin tildes ni espacios dobles."""
    # NFKD separa cada letra de su tilde; luego descartamos las tildes
    separado = unicodedata.normalize("NFKD", str(texto))
    sin_tildes = "".join(c for c in separado if not unicodedata.combining(c))
    return " ".join(sin_tildes.upper().split())


def normalizar(nombre):
    """Recibe el nombre de un curso y lo deja comparable: 'Métodos I' -> 'METODOS 1'."""
    texto = quitar_tildes(nombre)
    texto = re.sub(r"\(E\)", "", texto).strip()  # marca de electivo
    palabras = texto.split()
    if palabras and palabras[-1] in ROMANOS:
        palabras[-1] = ROMANOS[palabras[-1]]
    return " ".join(palabras)


def detectar_malla(codigo):
    """Recibe un código de curso y devuelve 2025, 2017 o None."""
    codigo = str(codigo)
    if codigo.startswith("25"):
        return 2025
    if codigo.startswith("17"):
        return 2017
    return None


def hora_a_minutos(hora):
    """'07:50' -> 470"""
    horas, minutos = hora.split(":")
    return int(horas) * 60 + int(minutos)


def minutos_a_hora(minutos):
    """470 -> '07:50'"""
    return f"{minutos // 60:02d}:{minutos % 60:02d}"
