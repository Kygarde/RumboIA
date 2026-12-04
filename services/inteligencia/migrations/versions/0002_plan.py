"""Iteración 3C · plan (HU-013 a HU-016). Completa las tablas del plan creadas en 0001:
- planes.usuario_id: dueño del plan (anti-IDOR sin cruzar con analisis en cada consulta).
- planes.generando_desde / error_codigo: generación asíncrona con 202 + polling (HU-013 esc. 3, HU-014).
- un plan por análisis (idempotencia del worker ante eventos repetidos).
- acciones.canal: dónde se gasta cada acción; la recomendación de inversión se agrupa por canal (HU-015).
- version_actual = 0 mientras la primera versión se genera.

Revision ID: 0002
Revises: 0001
"""
from alembic import op

revision = "0002"
down_revision = "0001"

UP = """
ALTER TABLE inteligencia.planes
  ADD COLUMN usuario_id      uuid NOT NULL,
  ADD COLUMN generando_desde timestamptz,
  ADD COLUMN error_codigo    varchar(20),
  ALTER COLUMN version_actual SET DEFAULT 0,
  ADD CONSTRAINT ck_planes_version CHECK (version_actual >= 0);
CREATE UNIQUE INDEX ux_planes_analisis ON inteligencia.planes (analisis_id);
CREATE INDEX ix_planes_usuario_fecha ON inteligencia.planes (usuario_id, created_at DESC);   -- «plan actual»

ALTER TABLE inteligencia.acciones ADD COLUMN canal varchar(60) NOT NULL DEFAULT 'Otros';
"""

DOWN = """
ALTER TABLE inteligencia.acciones DROP COLUMN IF EXISTS canal;
DROP INDEX IF EXISTS inteligencia.ix_planes_usuario_fecha;
DROP INDEX IF EXISTS inteligencia.ux_planes_analisis;
ALTER TABLE inteligencia.planes
  DROP CONSTRAINT IF EXISTS ck_planes_version,
  ALTER COLUMN version_actual SET DEFAULT 1,
  DROP COLUMN IF EXISTS error_codigo,
  DROP COLUMN IF EXISTS generando_desde,
  DROP COLUMN IF EXISTS usuario_id;
"""


def upgrade() -> None:
    op.execute(UP)


def downgrade() -> None:
    op.execute(DOWN)
