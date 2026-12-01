"""Alembic: cada servicio versiona SOLO su esquema y guarda su tabla de versiones dentro de él."""
import os

from alembic import context
from sqlalchemy import create_engine, text

ESQUEMA = "inteligencia"
url = os.environ["DATABASE_URL"]


def run_migrations_online() -> None:
    motor = create_engine(url)
    with motor.begin() as conn:
        # CREATE SCHEMA IF NOT EXISTS exige permiso CREATE sobre toda la BD aunque el esquema exista.
        # El rol del servicio solo es dueño de su esquema (creado por infra/postgres/init), así que se verifica primero.
        existe = conn.execute(text("SELECT 1 FROM pg_namespace WHERE nspname = :e"), {"e": ESQUEMA}).scalar()
        if not existe:
            conn.execute(text(f"CREATE SCHEMA {ESQUEMA}"))
        conn.execute(text(f"SET search_path TO {ESQUEMA}, public"))
        context.configure(connection=conn, version_table_schema=ESQUEMA, include_schemas=True)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
