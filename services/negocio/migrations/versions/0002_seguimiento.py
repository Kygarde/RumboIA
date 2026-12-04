"""Iteración 4A · seguimiento (HU-019). Completa metas_plan y ventas creadas en 0001:
- metas_plan.estrategia_principal y aprobado_at: llegan en PlanAprobado; la meta vigente es la última aprobada.
- metas_semana: cuánto invierte el cronograma cada semana (KPI «Inversión a la fecha»). Tabla aparte en lugar de un arreglo.
- índice de ventas por plan.

Revision ID: 0002
Revises: 0001
"""
from alembic import op

revision = "0002"
down_revision = "0001"

UP = """
ALTER TABLE negocio.metas_plan
  ADD COLUMN estrategia_principal varchar(160),
  ADD COLUMN aprobado_at timestamptz NOT NULL DEFAULT now();
CREATE INDEX ix_metas_negocio_aprobado ON negocio.metas_plan (negocio_id, aprobado_at DESC);   -- «meta vigente»

CREATE TABLE negocio.metas_semana (
  plan_id   uuid     NOT NULL REFERENCES negocio.metas_plan(plan_id) ON DELETE CASCADE,
  semana    smallint NOT NULL CHECK (semana BETWEEN 1 AND 4),
  inversion numeric(12,2) NOT NULL CHECK (inversion >= 0),
  PRIMARY KEY (plan_id, semana)
);

CREATE INDEX ix_ventas_plan ON negocio.ventas (plan_id, fecha) WHERE deleted_at IS NULL;   -- avance del plan
"""

DOWN = """
DROP INDEX IF EXISTS negocio.ix_ventas_plan;
DROP TABLE IF EXISTS negocio.metas_semana;
DROP INDEX IF EXISTS negocio.ix_metas_negocio_aprobado;
ALTER TABLE negocio.metas_plan DROP COLUMN IF EXISTS aprobado_at, DROP COLUMN IF EXISTS estrategia_principal;
"""


def upgrade() -> None:
    op.execute(UP)


def downgrade() -> None:
    op.execute(DOWN)
