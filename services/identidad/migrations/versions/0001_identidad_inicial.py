"""Esquema inicial de svc-identidad (docs/modelo_datos/esquema_v1.sql, sección 1).

Revision ID: 0001
Revises:
"""
from alembic import op

revision = "0001"
down_revision = None

UP = """
CREATE TYPE identidad.rol_usuario    AS ENUM ('emprendedor', 'aliado', 'admin');
CREATE TYPE identidad.estado_usuario AS ENUM ('activo', 'bloqueado', 'eliminado');

CREATE OR REPLACE FUNCTION identidad.set_updated_at() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at := now(); RETURN NEW; END $$;

CREATE TABLE identidad.usuarios (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email              citext       NOT NULL,
  password_hash      text         NOT NULL,
  nombre             varchar(120) NOT NULL,
  rol                identidad.rol_usuario    NOT NULL,
  estado             identidad.estado_usuario NOT NULL DEFAULT 'activo',
  acepto_terminos_at timestamptz  NOT NULL,
  bloqueado_hasta    timestamptz,
  created_at         timestamptz  NOT NULL DEFAULT now(),
  updated_at         timestamptz  NOT NULL DEFAULT now(),
  deleted_at         timestamptz
);
CREATE UNIQUE INDEX ux_usuarios_email_vivo ON identidad.usuarios (email) WHERE deleted_at IS NULL;
CREATE INDEX ix_usuarios_rol_estado ON identidad.usuarios (rol, estado);
CREATE TRIGGER trg_updated_at BEFORE UPDATE ON identidad.usuarios FOR EACH ROW EXECUTE FUNCTION identidad.set_updated_at();

CREATE TABLE identidad.sesiones (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  usuario_id  uuid NOT NULL REFERENCES identidad.usuarios(id) ON DELETE CASCADE ON UPDATE RESTRICT,
  jti         uuid NOT NULL UNIQUE,
  expira_at   timestamptz NOT NULL,
  revocada_at timestamptz,
  ip          inet,
  user_agent  varchar(255),
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_sesiones_usuario ON identidad.sesiones (usuario_id);

CREATE TABLE identidad.intentos_login (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email      citext  NOT NULL,
  exito      boolean NOT NULL,
  ip         inet,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_intentos_email_fecha ON identidad.intentos_login (email, created_at DESC);

CREATE TABLE identidad.eventos_procesados (
  event_id     uuid PRIMARY KEY,
  procesado_at timestamptz NOT NULL DEFAULT now()
);
"""

DOWN = """
DROP TABLE IF EXISTS identidad.eventos_procesados, identidad.intentos_login, identidad.sesiones, identidad.usuarios;
DROP FUNCTION IF EXISTS identidad.set_updated_at();
DROP TYPE IF EXISTS identidad.estado_usuario, identidad.rol_usuario;
"""


def upgrade() -> None:
    op.execute(UP)


def downgrade() -> None:
    op.execute(DOWN)
