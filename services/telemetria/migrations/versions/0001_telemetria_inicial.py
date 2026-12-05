"""Esquema inicial de svc-telemetria (docs/modelo_datos/esquema_v1.sql, sección 5).

Revision ID: 0001
Revises:
"""
from alembic import op

revision = "0001"
down_revision = None

UP = """
CREATE TABLE telemetria.eventos (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  event_id       uuid NOT NULL UNIQUE,
  tipo           varchar(60) NOT NULL,
  productor      varchar(30) NOT NULL,
  usuario_id     uuid,
  rol            varchar(20),
  correlation_id uuid,
  payload        jsonb NOT NULL DEFAULT '{}'::jsonb,
  duracion_ms    integer,
  ocurrido_at    timestamptz NOT NULL,
  created_at     timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_eventos_tipo_fecha    ON telemetria.eventos (tipo, ocurrido_at DESC);
CREATE INDEX ix_eventos_usuario_fecha ON telemetria.eventos (usuario_id, ocurrido_at);

CREATE TABLE telemetria.requests_log (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  servicio       varchar(30)  NOT NULL,
  metodo         varchar(8)   NOT NULL,
  ruta_plantilla varchar(120) NOT NULL,
  status         smallint     NOT NULL,
  duracion_ms    integer      NOT NULL CHECK (duracion_ms >= 0),
  es_ruta_ia     boolean      NOT NULL DEFAULT false,
  correlation_id uuid,
  created_at     timestamptz  NOT NULL DEFAULT now()
);
CREATE INDEX ix_requests_fecha  ON telemetria.requests_log (created_at DESC);
CREATE INDEX ix_requests_status ON telemetria.requests_log (status, created_at DESC);
"""

DOWN = "DROP TABLE IF EXISTS telemetria.requests_log, telemetria.eventos;"


def upgrade() -> None:
    op.execute(UP)


def downgrade() -> None:
    op.execute(DOWN)
