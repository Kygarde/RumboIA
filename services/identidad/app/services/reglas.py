"""Reglas de validación del dominio de identidad."""
import re

MIN_LARGO = 8
MAX_FALLOS = 5          # HU-002 esc. 3
VENTANA_MIN = 15        # minutos de ventana y de bloqueo


def reglas_password(password: str) -> list[str]:
    """Devuelve la lista de reglas que NO se cumplen (HU-001 esc. 3)."""
    faltan = []
    if len(password) < MIN_LARGO:
        faltan.append(f"Al menos {MIN_LARGO} caracteres")
    if not re.search(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]", password):
        faltan.append("Al menos una letra")
    if not re.search(r"\d", password):
        faltan.append("Al menos un número")
    return faltan


def normalizar_email(email: str) -> str:
    return email.strip().lower()
