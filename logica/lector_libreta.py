"""Lee la libreta de notas en PDF. No lee ni guarda el DNI: solo las filas de cursos."""
import re

import pandas as pd
import pdfplumber

COLUMNAS = ["codigo", "curso", "anio", "semestre", "componente", "nota",
            "condicion", "matricula", "creditos", "periodo"]

# Ejemplo: 1 25001 1 1 ÁLGEBRA LINEAL D 16 Aprobado 1 4.00 2025-A
PATRON_FILA = re.compile(
    r"^\d+\s+(?P<codigo>\d{5,7})\s+(?P<anio>\d+)\s+(?P<semestre>\d+)\s+"
    r"(?P<curso>.+?)\s+(?P<componente>[DEFG])\s+(?P<nota>\d{1,2})\s+"
    r"(?P<condicion>\D+?)\s+(?P<matricula>\d+)\s+(?P<creditos>\d+(?:\.\d+)?)\s+"
    r"(?P<periodo>\d{4}-\w)$"
)


def arreglar_tildes(texto):
    """Repara textos como 'CÃ(cid:129)LCULO' y devuelve 'CÁLCULO'."""
    # pdfplumber escribe (cid:129) cuando no conoce un carácter
    texto = re.sub(r"\(cid:(\d+)\)", lambda m: chr(int(m.group(1))), texto)
    try:
        datos = bytearray()
        for letra in texto:
            try:
                datos += letra.encode("cp1252")
            except UnicodeEncodeError:
                datos += letra.encode("latin-1")
        return datos.decode("utf-8")
    except UnicodeError:
        return texto  # no estaba roto


def leer_libreta(archivo):
    """Recibe el PDF (ruta o archivo subido) y devuelve la tabla de cursos."""
    cursos = []
    with pdfplumber.open(archivo) as pdf:
        for pagina in pdf.pages:
            for linea in (pagina.extract_text() or "").splitlines():
                fila = PATRON_FILA.match(linea.strip())
                if fila:
                    curso = fila.groupdict()
                    curso["curso"] = arreglar_tildes(curso["curso"])
                    cursos.append(curso)

    if not cursos:
        raise ValueError("El PDF no parece una libreta de notas de la UNSA.")

    tabla = pd.DataFrame(cursos, columns=COLUMNAS)
    for columna in ["anio", "semestre", "nota", "matricula"]:
        tabla[columna] = tabla[columna].astype(int)
    tabla["creditos"] = tabla["creditos"].astype(float)
    return tabla
