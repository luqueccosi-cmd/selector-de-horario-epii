# App académica EPII – UNSA

TIF del curso **Algoritmos y Programación** (Ingeniería Industrial, UNSA). Aplicación web hecha con Python y Streamlit
que reúne la información académica del estudiante: libreta, malla, horarios y aulas.

## Qué hace

| Módulo | Para qué sirve |
|---|---|
| **Inicio** | Resumen de tu avance, accesos rápidos y próximas clases |
| **Cargar datos** | Subir la libreta (PDF), elegir malla y plan de funcionamiento, guardar tu horario del semestre y tu historial de notas |
| **Mi libreta** | Promedio ponderado, créditos y gráfico de notas por curso |
| **Malla** | Red de cursos y prerrequisitos; qué aprobaste y qué puedes llevar; simulación de cursos aprobados |
| **¿Qué nota necesito?** | La nota que falta en una o varias evaluaciones para llegar a la meta, con recomendaciones |
| **Horarios** | Combinaciones de grupos sin cruces, en tabla de horario con un color por curso; descarga en Excel con el formato de la matrícula |
| **Horas libres del grupo** | Grupos con código de invitación: bloques en que todos están libres |
| **Aulas libres** | Aulas sin clase en un día y hora |

## Instalar y correr (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Se abre en http://localhost:8501. Para entrar hace falta una cuenta, así que antes hay que configurar Supabase:

1. Crear un proyecto en https://supabase.com.
2. En **SQL Editor**, pegar y ejecutar `supabase/progreso.sql` y después `supabase/grupos.sql`.
3. En **Authentication > Sign In / Providers > Email**, desactivar «Confirm email».
4. Copiar la dirección del proyecto y la clave **publishable** (o `anon`) en `.streamlit/secrets.toml`:

```
SUPABASE_URL = "https://xxxx.supabase.co"
SUPABASE_KEY = "sb_publishable_..."
```

Nunca pongas ahí la clave `secret` ni `service_role`.

## Cómo está organizado

```
app.py            Punto de entrada: ingreso y menú lateral
cuenta.py         Pantalla de ingreso y guardado automático del avance
inicio.py         Pantalla "Cargar datos"
paginas/          Una pantalla por módulo
logica/           Algoritmos y lectura de archivos (funciones de Python, sin Streamlit)
graficos.py       Gráficas con Matplotlib y Seaborn
estilo.py         Colores, CSS y componentes visuales
supabase/         SQL que crea la tabla del progreso
datos/            Mallas, planes de funcionamiento y ejemplos
docs/             Documentación por módulo, resumen de librerías y guion de exposición
```

La carpeta `logica/` no depende de Streamlit: cada función se puede probar sola.

## Librerías

Streamlit, pandas, NumPy, Matplotlib, Seaborn, Plotly (solo la red de la malla), openpyxl, pdfplumber y requests (para hablar con Supabase).
Detalle en [`docs/resumen_librerias.md`](docs/resumen_librerias.md).

## Privacidad

- La libreta se procesa en memoria y no se guarda. El C.U.I., el nombre y el DNI de la cabecera solo se usan para el Excel del horario y no van en el archivo de progreso.
- Cada cuenta guarda en Supabase el nombre, las notas, la malla y el horario elegido. No guarda el PDF, el DNI ni el C.U.I.
- La contraseña la guarda Supabase cifrada. Cada persona solo puede leer su propia fila; quien administra el proyecto de Supabase puede ver los datos.
- En «Cargar datos» hay un botón para borrar lo guardado.
- `datos/privado/` y los PDF están en `.gitignore`: **no subir libretas reales** al repositorio.
- El avance (notas, malla y horario del semestre) se guarda solo en la cuenta y se puede borrar desde «Cargar datos».

## Publicar

1. Subir el proyecto a GitHub (rama `main`).
2. En https://share.streamlit.io crear una app desde el repositorio, con `app.py` como archivo principal.
3. En **Settings > Secrets** de la app, pegar las dos líneas de `secrets.toml`.

Cada cambio en `main` actualiza la app publicada.

## Datos por confirmar

- Nota aprobatoria: 10.5 (`logica/utilidades.py`).
- Lectura de libretas de la malla 2017: aún no se probó con una libreta real de esa malla.
