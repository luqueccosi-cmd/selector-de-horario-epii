"""Cuentas y progreso en Supabase, usando su API web con requests.

La contraseña solo viaja a Supabase (que la guarda cifrada); la app no la guarda.
`proyecto` es (dirección, clave pública) del proyecto de Supabase.
"""
import json
import re
import secrets

import requests

ESPERA = 15  # segundos como máximo por cada pedido
LETRAS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # sin 0, O, 1 ni I, que se confunden


def _pedir(proyecto, metodo, ruta, token=None, extra=None, **datos):
    """Hace un pedido a Supabase y devuelve la respuesta."""
    url, clave = proyecto
    cabeceras = {"apikey": clave, **(extra or {})}
    if token:
        cabeceras["Authorization"] = f"Bearer {token}"
    try:
        return requests.request(metodo, url + ruta, headers=cabeceras, timeout=ESPERA, **datos)
    except requests.RequestException:
        raise ValueError("No se pudo conectar con el servidor. Revisa tu internet e inténtalo otra vez.")


def _sesion(respuesta):
    """Convierte la respuesta de ingreso en un diccionario de sesión, o lanza ValueError."""
    datos = respuesta.json()
    if not respuesta.ok:
        mensaje = datos.get("msg") or datos.get("error_description") or "No se pudo ingresar."
        traducciones = {"Invalid login credentials": "Correo o contraseña incorrectos.",
                        "User already registered": "Ya existe una cuenta con ese correo."}
        raise ValueError(traducciones.get(mensaje, mensaje))
    if "access_token" not in datos:
        raise ValueError("Cuenta creada. Confirma tu correo y luego entra en «Ingresar».")
    usuario = datos["user"]
    return {"token": datos["access_token"], "renovar": datos["refresh_token"], "id": usuario["id"],
            "nombre": usuario.get("user_metadata", {}).get("nombre", "")}


def crear_cuenta(proyecto, nombre, correo, contrasena):
    """Registra un usuario y devuelve su sesión."""
    cuerpo = {"email": correo.strip().lower(), "password": contrasena, "data": {"nombre": nombre.strip()}}
    return _sesion(_pedir(proyecto, "POST", "/auth/v1/signup", json=cuerpo))


def iniciar_sesion(proyecto, correo, contrasena):
    """Devuelve la sesión si el correo y la contraseña son correctos."""
    cuerpo = {"email": correo.strip().lower(), "password": contrasena}
    return _sesion(_pedir(proyecto, "POST", "/auth/v1/token?grant_type=password", json=cuerpo))


def _pedir_tabla(proyecto, sesion, metodo, ruta, extra=None, **datos):
    """Pedido a la tabla progreso. El permiso dura una hora: si venció, lo renueva y repite."""
    respuesta = _pedir(proyecto, metodo, ruta, sesion["token"], extra, **datos)
    if respuesta.status_code == 401:
        nueva = _sesion(_pedir(proyecto, "POST", "/auth/v1/token?grant_type=refresh_token",
                               json={"refresh_token": sesion["renovar"]}))
        sesion.update(nueva)
        respuesta = _pedir(proyecto, metodo, ruta, sesion["token"], extra, **datos)
    if not respuesta.ok:
        raise ValueError("El servidor no pudo completar la operación.")
    return respuesta


def cargar(proyecto, sesion):
    """Devuelve el texto JSON del progreso guardado, o None si todavía no hay."""
    filas = _pedir_tabla(proyecto, sesion, "GET", "/rest/v1/progreso?select=datos").json()
    return json.dumps(filas[0]["datos"]) if filas else None


def guardar(proyecto, sesion, contenido):
    """Guarda el texto JSON del progreso; si ya había una fila, la reemplaza."""
    _pedir_tabla(proyecto, sesion, "POST", "/rest/v1/progreso",
                 extra={"Prefer": "resolution=merge-duplicates"},
                 json={"usuario": sesion["id"], "datos": json.loads(contenido)})


def borrar(proyecto, sesion):
    """Borra el progreso guardado del usuario."""
    _pedir_tabla(proyecto, sesion, "DELETE", f"/rest/v1/progreso?usuario=eq.{sesion['id']}")


# ---------- Grupos con código de invitación ----------
def nuevo_codigo():
    """Código al azar de 8 letras y números, difícil de adivinar."""
    return "".join(secrets.choice(LETRAS) for _ in range(8))


def limpiar_codigo(texto):
    """Pasa a mayúsculas y comprueba la forma del código, o lanza ValueError."""
    codigo = texto.strip().upper()
    if not re.fullmatch(f"[{LETRAS}]{{8}}", codigo):
        raise ValueError("El código tiene 8 letras o números. Revísalo.")
    return codigo


def unirse(proyecto, sesion, codigo, nombre, horario):
    """Me agrega al grupo. horario: lista de (día, inicio, fin) ocupados, en minutos."""
    fila = {"codigo": codigo, "usuario": sesion["id"], "nombre": nombre[:60] or "Integrante", "horario": horario}
    _pedir_tabla(proyecto, sesion, "POST", "/rest/v1/miembros",
                 extra={"Prefer": "resolution=merge-duplicates"}, json=fila)


def mis_grupos(proyecto, sesion):
    """Códigos de los grupos en los que estoy."""
    ruta = f"/rest/v1/miembros?select=codigo&usuario=eq.{sesion['id']}&order=codigo"
    return [fila["codigo"] for fila in _pedir_tabla(proyecto, sesion, "GET", ruta).json()]


def integrantes(proyecto, sesion, codigo):
    """Las filas (usuario, nombre, horario) de un grupo en el que estoy."""
    ruta = f"/rest/v1/miembros?select=usuario,nombre,horario&codigo=eq.{codigo}&order=nombre"
    return _pedir_tabla(proyecto, sesion, "GET", ruta).json()


def salir_del_grupo(proyecto, sesion, codigo):
    _pedir_tabla(proyecto, sesion, "DELETE", f"/rest/v1/miembros?codigo=eq.{codigo}&usuario=eq.{sesion['id']}")


def actualizar_en_grupos(proyecto, sesion, nombre, horario):
    """Pone mi nombre y horario al día en todos mis grupos (si no estoy en ninguno, no pasa nada)."""
    _pedir_tabla(proyecto, sesion, "PATCH", f"/rest/v1/miembros?usuario=eq.{sesion['id']}",
                 json={"nombre": nombre[:60] or "Integrante", "horario": horario})


def salir_de_todos(proyecto, sesion):
    _pedir_tabla(proyecto, sesion, "DELETE", f"/rest/v1/miembros?usuario=eq.{sesion['id']}")
