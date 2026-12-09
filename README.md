# App académica EPII – UNSA

TIF del curso **Algoritmos y Programación** (Ingeniería Industrial, UNSA). Aplicación web hecha con Python y Streamlit
que reúne la información académica del estudiante: libreta, malla, horarios y aulas.

## Qué hace

| Módulo | Para qué sirve |
|---|---|
| **Inicio** | Resumen de tu avance, accesos rápidos y próximas clases |
| **Cargar datos** | Subir la libreta (PDF), elegir malla y plan de funcionamiento, guardar o retomar tu progreso |
| **Mi libreta** | Promedio ponderado, créditos y gráfico de notas por curso |
| **Malla** | Red de cursos y prerrequisitos; qué aprobaste y qué puedes llevar; simulación de cursos aprobados |
| **¿Qué nota necesito?** | La nota que falta en una evaluación para llegar a la nota deseada |
| **Horarios** | Combinaciones de grupos sin cruces, en tabla de horario con un color por curso; descarga en Excel con el formato de la matrícula |
| **Horas libres del grupo** | Bloques en que todos los integrantes están libres |
| **Aulas libres** | Aulas sin clase en un día y hora |

## Instalar y correr (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Se abre en http://localhost:8501. Al entrar se pide crear una cuenta (correo y contraseña) o ingresar.

## Cómo está organizado

```
app.py            Punto de entrada: menú y bienvenida
bienvenida.py     Pantalla de ingreso / crear cuenta
inicio.py         Pantalla "Cargar datos"
pages/            Una pantalla por módulo
logica/           Algoritmos y lectura de archivos (funciones de Python, sin Streamlit)
graficos.py       Gráficas con Matplotlib y Seaborn
estilo.py         Colores, CSS y componentes visuales
datos/            Mallas, planes de funcionamiento y ejemplos
docs/             Documentación por módulo, resumen de librerías y guion de exposición
```

La carpeta `logica/` no depende de Streamlit: cada función se puede probar sola.

## Librerías

Streamlit, pandas, NumPy, Matplotlib, Seaborn, Plotly (solo la red de la malla), openpyxl y pdfplumber.
Detalle en [`docs/resumen_librerias.md`](docs/resumen_librerias.md).

## Privacidad

- La libreta se procesa en memoria: no se guarda y **no se lee el DNI**.
- Solo las cuentas se guardan, en `datos/privado/cuentas.db` (nombre, correo y contraseña cifrada con PBKDF2).
- `datos/privado/` y los PDF están en `.gitignore`: **no subir libretas reales** al repositorio.
- El progreso (notas, malla y horario elegido) se descarga como archivo `mi_progreso_epii.json` y se vuelve a subir cuando se quiere retomar.

## Publicar

1. Subir el proyecto a GitHub (rama `main`).
2. En https://share.streamlit.io crear una app desde el repositorio, con `app.py` como archivo principal.

Cada cambio en `main` actualiza la app publicada.

> **Limitación:** Streamlit Community Cloud borra los archivos al reiniciar la app, así que las cuentas
> (`cuentas.db`) no se conservan allí. Para que persistan haría falta una base de datos en línea.

## Datos por confirmar

- Nota aprobatoria: 10.5 (`logica/utilidades.py`).
- Lectura de libretas de la malla 2017: aún no se probó con una libreta real de esa malla.
