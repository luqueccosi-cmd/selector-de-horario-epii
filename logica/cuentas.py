"""Cuentas de usuario con SQLite. Solo guarda nombre, correo y la contraseña cifrada."""
import hashlib
import os
import re
import sqlite3
from pathlib import Path

RUTA_BD = Path(__file__).resolve().parent.parent / "datos" / "privado" / "cuentas.db"
MINIMO_CLAVE = 6


def _conectar():
    """Abre la base (la crea con su tabla si no existe)."""
    RUTA_BD.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(RUTA_BD)
    conexion.execute("CREATE TABLE IF NOT EXISTS usuarios "
                     "(correo TEXT PRIMARY KEY, nombre TEXT, sal BLOB, clave BLOB)")
    return conexion


def cifrar(contrasena, sal):
    """Convierte la contraseña en un hash: nunca se guarda tal cual."""
    return hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, 200_000)


def crear_cuenta(nombre, correo, contrasena):
    """Registra un usuario. Lanza ValueError con un mensaje claro si algo está mal."""
    correo = correo.strip().lower()
    if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", correo):
        raise ValueError("Escribe un correo válido.")
    if len(contrasena) < MINIMO_CLAVE:
        raise ValueError(f"La contraseña debe tener al menos {MINIMO_CLAVE} caracteres.")
    sal = os.urandom(16)  # número al azar para que dos claves iguales no den el mismo hash
    with _conectar() as conexion:
        try:
            conexion.execute("INSERT INTO usuarios VALUES (?, ?, ?, ?)",
                             (correo, nombre.strip(), sal, cifrar(contrasena, sal)))
        except sqlite3.IntegrityError:
            raise ValueError("Ya existe una cuenta con ese correo.")


def iniciar_sesion(correo, contrasena):
    """Devuelve el nombre del usuario si el correo y la contraseña son correctos; si no, None."""
    with _conectar() as conexion:
        fila = conexion.execute("SELECT nombre, sal, clave FROM usuarios WHERE correo = ?",
                                (correo.strip().lower(),)).fetchone()
    if fila is None:
        return None
    nombre, sal, clave = fila
    return nombre if cifrar(contrasena, sal) == clave else None
