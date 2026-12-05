"""Genera el par de llaves RS256 y las agrega a .env (en base64) si aún no existen.
Uso: python scripts/generar_llaves_jwt.py      (requiere: pip install cryptography)"""
import base64
import pathlib
import secrets

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

RAIZ = pathlib.Path(__file__).resolve().parents[1]
ENV, EJEMPLO = RAIZ / ".env", RAIZ / ".env.example"


def main() -> None:
    texto = ENV.read_text(encoding="utf-8") if ENV.exists() else EJEMPLO.read_text(encoding="utf-8")
    if "JWT_PRIVATE_KEY=LS0t" in texto:
        print(".env ya tiene llaves JWT; no se cambió nada.")
        return
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    pub = k.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    valores = {
        "JWT_PRIVATE_KEY": base64.b64encode(priv).decode(),
        "JWT_PUBLIC_KEY": base64.b64encode(pub).decode(),
        "POSTGRES_PASSWORD": secrets.token_urlsafe(18),
        "IDENTIDAD_DB_PASSWORD": secrets.token_urlsafe(18),
        "TELEMETRIA_DB_PASSWORD": secrets.token_urlsafe(18),
    }
    lineas = []
    for linea in texto.splitlines():
        clave = linea.split("=", 1)[0]
        lineas.append(f"{clave}={valores.pop(clave)}" if clave in valores and linea.strip().endswith("=") else linea)
    lineas += [f"{k}={v}" for k, v in valores.items()]
    ENV.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(".env listo con llaves JWT y contraseñas de BD aleatorias. No lo subas a Git.")


if __name__ == "__main__":
    main()
