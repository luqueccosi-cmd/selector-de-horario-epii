"""Lee el horario de la matrícula cuando es una foto (o un PDF hecho de una foto), con OCR.

El OCR devuelve cada línea de texto con su posición. Con eso se arma la tabla:
 - los títulos «Lunes», «Martes»... dan las columnas;
 - las etiquetas «07:00/07:50»... dan las filas;
 - cada grupo de líneas de una columna es una clase, y su altura dice cuántas franjas ocupa.
"""
import difflib
import io
import math
import re

import numpy as np
from PIL import Image, ImageOps

from logica.utilidades import DIAS, hora_a_minutos, quitar_tildes

_motor = None  # el modelo de OCR tarda en cargar: se crea una sola vez
HORA = re.compile(r"(\d\d:\d\d)/(\d\d:\d\d)")


def imagen_desde_bytes(datos):
    """Abre una foto (JPG/PNG) o la primera página de un PDF como imagen de tamaño razonable."""
    if datos[:4] == b"%PDF":
        import pypdfium2
        imagen = pypdfium2.PdfDocument(datos)[0].render(scale=2.5).to_pil()
    else:
        imagen = ImageOps.exif_transpose(Image.open(io.BytesIO(datos)))  # respeta la rotación del celular
    imagen = imagen.convert("RGB")
    imagen.thumbnail((2200, 2200))
    return imagen


def _lineas(imagen):
    """Líneas de texto como (x, y, alto, texto), con el centro de cada una en píxeles."""
    global _motor
    if _motor is None:
        from rapidocr import RapidOCR
        _motor = RapidOCR()
    resultado = _motor(np.array(imagen))
    if resultado.boxes is None:
        return []
    lineas = []
    for caja, texto in zip(resultado.boxes, resultado.txts):
        x0, x1 = float(caja[:, 0].min()), float(caja[:, 0].max())
        y, alto = float(caja[:, 1].mean()), float(caja[:, 1].max() - caja[:, 1].min())
        pegada = re.match(r"(\d\d:\d\d/\d\d:\d\d)\s*(\S.*)", texto)
        if pegada:  # «09:40/10:30COMPRENSIÓNY»: la hora y el texto salieron en una sola línea
            ancho_letra = (x1 - x0) / len(texto)
            lineas.append((x0 + ancho_letra * 5.5, y, alto, pegada[1]))
            lineas.append((x1 - ancho_letra * len(pegada[2]) / 2, y, alto, pegada[2]))
        else:
            lineas.append(((x0 + x1) / 2, y, alto, texto.strip()))
    return lineas


def _dia(texto):
    """El día que dice el texto aunque el OCR se equivoque en una letra («Miercoles», «Mlercoles»)."""
    nombres = {quitar_tildes(d).upper(): d for d in DIAS}
    parecido = difflib.get_close_matches(quitar_tildes(texto).upper().strip(), nombres, n=1, cutoff=0.8)
    return nombres[parecido[0]] if parecido else None


def _enderezar(imagen, angulo):
    """Gira la imagen para que la tabla quede recta (mismas coordenadas que usa celdas_desde_imagen)."""
    coseno, seno = math.cos(angulo), math.sin(angulo)
    return imagen.transform(imagen.size, Image.AFFINE, (coseno, -seno, 0, seno, coseno, 0), Image.BILINEAR,
                            fillcolor=(255, 255, 255))


def _bordes(recta, x_centro, ancho):
    """Alturas de las líneas horizontales de la tabla dentro de una columna. Vacío si no se ven."""
    try:
        import cv2
    except ImportError:
        return []
    gris = cv2.cvtColor(np.array(recta), cv2.COLOR_RGB2GRAY)
    oscuro = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 12)
    x0, x1 = int(max(x_centro - ancho * 0.45, 0)), int(min(x_centro + ancho * 0.45, gris.shape[1]))
    if x1 - x0 < 20:
        return []
    # solo sobreviven las rayas largas y seguidas: el texto, por grueso que sea, se borra
    largas = cv2.morphologyEx(oscuro[:, x0:x1], cv2.MORPH_OPEN,
                              cv2.getStructuringElement(cv2.MORPH_RECT, (max((x1 - x0) // 2, 10), 1)))
    lineas = []
    for y in np.where((largas > 0).mean(axis=1) > 0.4)[0]:
        if lineas and y - lineas[-1][-1] <= 3:  # las filas seguidas son una sola línea (gruesa)
            lineas[-1].append(y)
        else:
            lineas.append([y])
    return [float(np.mean(linea)) for linea in lineas]


def _alto_de_filas(filas, bordes):
    """Cada fila como (arriba, abajo, inicio, fin). Usa los bordes de la tabla; si faltan, la mitad hacia las vecinas."""
    resultado = []
    for i, (y, inicio, fin) in enumerate(filas):
        arriba = [b for b in bordes if b < y]
        abajo = [b for b in bordes if b > y]
        if arriba and abajo:
            techo, piso = max(arriba), min(abajo)
        else:
            antes = filas[i - 1][0] if i else y - (filas[1][0] - y)
            despues = filas[i + 1][0] if i + 1 < len(filas) else y + (y - filas[-2][0])
            techo, piso = (antes + y) / 2, (y + despues) / 2
        resultado.append((techo, piso, inicio, fin))
    return resultado


def celdas_desde_imagen(imagen):
    """Igual que celdas_desde_pdf, pero leyendo una imagen con OCR: [(dia, inicio, fin, texto)]."""
    lineas = _lineas(imagen)
    cabeceras = [(x, y, d) for x, y, _, t in lineas if (d := _dia(t))]
    if len(cabeceras) < 2:
        raise ValueError("No se ven los días (Lunes, Martes...) en la imagen. Toma la foto de frente y completa.")

    # La foto casi nunca sale derecha: se mide la inclinación de la fila de días y se endereza
    xs, ys = np.array([c[0] for c in cabeceras]), np.array([c[1] for c in cabeceras])
    angulo = math.atan(np.polyfit(xs, ys, 1)[0]) if len(cabeceras) > 2 else 0.0
    coseno, seno = math.cos(angulo), math.sin(angulo)
    derecha = [(x * coseno + y * seno, y * coseno - x * seno, alto, texto) for x, y, alto, texto in lineas]

    columnas = {}
    for x, y, _, texto in derecha:
        if (d := _dia(texto)):
            columnas.setdefault(d, []).append((x, y))
    columnas = {d: (np.mean([p[0] for p in ps]), np.mean([p[1] for p in ps])) for d, ps in columnas.items()}
    y_dias = float(np.mean([c[1] for c in columnas.values()]))
    x_dias = sorted(c[0] for c in columnas.values())
    ancho_columna = float(np.median(np.diff(x_dias))) if len(x_dias) > 1 else 150.0

    filas, textos = [], []  # filas = (y, inicio, fin)
    for x, y, alto, texto in derecha:
        hora = HORA.fullmatch(texto.replace(" ", ""))
        if hora and y > y_dias:
            filas.append((y, hora_a_minutos(hora[1]), hora_a_minutos(hora[2])))
        elif y > y_dias + alto and not _dia(texto):
            textos.append((x, y, alto, texto))
    if len(filas) < 2:
        raise ValueError("No se leen las horas (07:00/07:50...) en la imagen. Toma la foto de frente y completa.")
    filas.sort()
    recta = _enderezar(imagen, angulo)
    x_horas = float(np.median([x for x, y, _, t in derecha if HORA.fullmatch(t.replace(" ", ""))]))
    bordes_horas = _bordes(recta, x_horas, ancho_columna)
    filas = _alto_de_filas(filas, bordes_horas)

    # cada texto va a la columna de día más cercana
    por_dia = {d: [] for d in columnas}
    for x, y, alto, texto in textos:
        dia = min(columnas, key=lambda d: abs(columnas[d][0] - x))
        if abs(columnas[dia][0] - x) < ancho_columna * 0.55:
            por_dia[dia].append((y, alto, texto))

    clases = []
    for dia, items in por_dia.items():
        items.sort()
        bordes = _bordes(recta, columnas[dia][0], ancho_columna)
        grupos, actual = [], []
        for item in items:  # una línea de texto es de otra clase si hay un borde entre ambas o queda muy separada
            if actual and (any(actual[-1][0] < b < item[0] for b in bordes)
                           or item[0] - actual[-1][0] > max(item[1], actual[-1][1]) * 1.7):
                grupos.append(actual)
                actual = []
            actual.append(item)
        if actual:
            grupos.append(actual)
        for grupo in grupos:
            arriba = min(y - alto / 2 for y, alto, _ in grupo)
            abajo = max(y + alto / 2 for y, alto, _ in grupo)
            margen = 0.35 * grupo[0][1]  # el texto a veces roza el borde y la caja del OCR lo pisa un poco
            techo = [b for b in bordes if b < arriba + margen]
            piso = [b for b in bordes if b > abajo - margen]
            if techo and piso:  # con los bordes de la celda a la vista: las filas que ocupa
                arriba, abajo = max(techo), min(piso)
                tocadas = [f for f in filas if min(f[1], abajo) - max(f[0], arriba) > (f[1] - f[0]) * 0.5]
            else:  # sin bordes: las filas cuyo centro cae dentro del texto, o la más cercana
                tocadas = [f for f in filas if arriba <= (f[0] + f[1]) / 2 <= abajo]
                centro = (arriba + abajo) / 2
                tocadas = tocadas or [min(filas, key=lambda f: abs((f[0] + f[1]) / 2 - centro))]
            if tocadas:
                clases.append((dia, min(f[2] for f in tocadas), max(f[3] for f in tocadas),
                               " ".join(t for _, _, t in grupo)))
    if not clases:
        raise ValueError("No se reconoció ninguna clase en la imagen.")
    return clases
