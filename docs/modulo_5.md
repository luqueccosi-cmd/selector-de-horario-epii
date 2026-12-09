# Módulo 5 – Horas libres del grupo

## Qué hace
Cada integrante carga su horario y la app muestra los bloques en que **todos** están libres, con un mapa de calor de cuántos están libres en cada hora.

## Librerías y funciones clave
- Conjuntos de Python: `set`, resta `-` y intersección `&`.
- `openpyxl`: leer la hoja `datos` del Excel que exporta el módulo 4.
- `pandas`: `DataFrame` y `data_editor` para marcar horas a mano.
- `seaborn`: `sns.heatmap` para el mapa de calor, y `numpy` para armar la matriz (en `graficos.py`).
- `streamlit`: `radio`, `file_uploader`, `data_editor`, `slider`.

## Flujo
1. Cada horario se convierte en un conjunto de franjas ocupadas `(día, minuto)`, de 10 en 10 minutos.
2. Libres de cada uno = todas las franjas − ocupadas.
3. Libres de todos = intersección (`&`) de esos conjuntos.
4. Las franjas seguidas se unen en bloques ("Martes 14:00–15:40").

## Preguntas que podría hacer el profe
1. **¿Por qué conjuntos?** Restar e intersectar conjuntos es una línea de código y no hay que comparar hora por hora.
2. **¿Por qué franjas de 10 minutos?** Porque todas las horas del plan de funcionamiento son múltiplos de 10.
3. **¿Cómo se cargan los horarios?** Desde el módulo 4, desde su Excel o marcándolos a mano.
4. **¿Qué hace el mapa de calor?** Pinta más oscuro donde más integrantes están libres.
5. **¿Cómo unen franjas en bloques?** Ordenan los minutos de cada día y cortan cuando falta una franja seguida.
