"""Seed determinista de svc-identidad: una cuenta por rol con UUID fijos (idempotente).
Uso: python -m seeds.seed   (lee DATABASE_URL y SEED_PASSWORD)."""
import os
import uuid
from datetime import datetime, timezone

from sqlalchemy import create_engine, text

from app.adapters.hasher import HasherArgon2

CUENTAS = [
    (uuid.UUID("00000000-0000-4000-8000-000000000001"), "admin@rumbo.pe", "Admin Rumbo", "admin"),
    (uuid.UUID("00000000-0000-4000-8000-000000000002"), "emprendedor@rumbo.pe", "Dulce Mía", "emprendedor"),
    (uuid.UUID("00000000-0000-4000-8000-000000000003"), "aliado@rumbo.pe", "Estudio Lumen", "aliado"),
]


def main() -> None:
    if "SEED_PASSWORD" not in os.environ and os.environ.get("COOKIE_SECURE", "").lower() == "true":
        # Nube (ADR-025): el repo es público; sin una contraseña propia no se crean cuentas con la de ejemplo.
        print("seed identidad: omitido, falta SEED_PASSWORD en producción")
        return
    password = os.environ.get("SEED_PASSWORD", "Rumbo2026!")
    h = HasherArgon2().hash(password)
    motor = create_engine(os.environ["DATABASE_URL"])
    with motor.begin() as c:
        for uid, email, nombre, rol in CUENTAS:
            c.execute(text("""
                INSERT INTO identidad.usuarios (id, email, password_hash, nombre, rol, acepto_terminos_at)
                VALUES (:id, :email, :h, :nombre, CAST(:rol AS identidad.rol_usuario), :ahora)
                ON CONFLICT (id) DO NOTHING"""),
                dict(id=uid, email=email, h=h, nombre=nombre, rol=rol, ahora=datetime.now(timezone.utc)))
    print(f"seed identidad: {len(CUENTAS)} cuentas listas")


if __name__ == "__main__":
    main()
