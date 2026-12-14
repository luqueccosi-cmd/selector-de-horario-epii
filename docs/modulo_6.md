# Módulo 6 – Aulas libres

## Qué hace
Eliges día y hora y te muestra las aulas sin clase en ese momento y hasta qué hora siguen libres. También muestra el horario semanal de un aula.

## Librerías y funciones clave
- `pandas`: `groupby("aula")` y filtros `plan[plan["aula"] != "SIN AULA"]`.
- Conjuntos de franjas de 10 minutos: `(dia, minuto) in ocupadas`.
- `pandas`: la ocupación semanal del aula se muestra como tabla de horario (`mostrar_horario`).
- `streamlit`: `selectbox`, `time_input`, `slider`, `dataframe`.

## Flujo
1. Del plan de funcionamiento se arma una tabla: aula → franjas ocupadas.
2. Para el día y hora elegidos, un aula está libre si no tiene clase en ninguna franja de la duración pedida.
3. Se avanza franja por franja hasta la siguiente clase para saber hasta cuándo sigue libre.

## Preguntas que podría hacer el profe
1. **¿Cómo saben qué aulas existen?** Solo las que aparecen en el plan de funcionamiento; otras no se conocen.
2. **¿Cómo calculan "libre hasta"?** Avanzan de 10 en 10 minutos hasta encontrar una clase o llegar a las 21:10.
3. **¿Qué hacen con las clases sin aula?** Se ignoran porque no se sabe dónde se dictan.
4. **¿Por qué franjas de 10 minutos?** Porque todas las horas del plan son múltiplos de 10.
5. **¿Qué hace `groupby("aula")`?** Separa las clases por aula para calcular su ocupación.
