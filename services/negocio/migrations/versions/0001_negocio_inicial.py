"""Esquema inicial de svc-negocio (docs/modelo_datos/esquema_v1.sql, sección 2) + catálogo de canales.

Revision ID: 0001
Revises:
"""
from alembic import op

revision = "0001"
down_revision = None

UP = """
CREATE TYPE negocio.antiguedad AS ENUM ('menos_1_anio', '1_a_3_anios', 'mas_3_anios');
CREATE TYPE negocio.objetivo   AS ENUM ('primeras_ventas', 'clientes_frecuentes', 'subir_precio');

CREATE TABLE negocio.negocios (
  id                       uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  usuario_id               uuid NOT NULL,            -- ref. lógica a identidad.usuarios
  nombre                   varchar(120),
  rubro                    varchar(40) NOT NULL DEFAULT 'reposteria',
  distrito                 varchar(80),
  antiguedad               negocio.antiguedad,
  onboarding_paso          smallint NOT NULL DEFAULT 0 CHECK (onboarding_paso BETWEEN 0 AND 4),
  onboarding_completado_at timestamptz,
  created_at               timestamptz NOT NULL DEFAULT now(),
  updated_at               timestamptz NOT NULL DEFAULT now(),
  deleted_at               timestamptz
);
CREATE UNIQUE INDEX ux_negocios_usuario_vivo ON negocio.negocios (usuario_id) WHERE deleted_at IS NULL;

-- Catálogo de canales (normaliza el atributo multivaluado "¿dónde vendes?")
CREATE TABLE negocio.canales_venta (
  id     smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  codigo varchar(30) NOT NULL UNIQUE,
  nombre varchar(60) NOT NULL
);

CREATE TABLE negocio.negocio_canales (
  negocio_id uuid     NOT NULL REFERENCES negocio.negocios(id)      ON DELETE CASCADE  ON UPDATE RESTRICT,
  canal_id   smallint NOT NULL REFERENCES negocio.canales_venta(id) ON DELETE RESTRICT ON UPDATE RESTRICT,
  PRIMARY KEY (negocio_id, canal_id)
);

CREATE TABLE negocio.productos (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  negocio_id  uuid NOT NULL REFERENCES negocio.negocios(id) ON DELETE CASCADE ON UPDATE RESTRICT,
  nombre      varchar(120)  NOT NULL,
  costo       numeric(10,2) NOT NULL CHECK (costo >= 0),
  precio      numeric(10,2) NOT NULL CHECK (precio > 0),
  -- Columna derivada almacenada: evita recalcular y no rompe 3FN (depende solo de la fila)
  margen_pct  numeric(6,2) GENERATED ALWAYS AS (round((precio - costo) / precio * 100, 2)) STORED,
  foto_url    varchar(500),
  activo      boolean NOT NULL DEFAULT true,
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now(),
  deleted_at  timestamptz
);
CREATE INDEX ix_productos_negocio ON negocio.productos (negocio_id) WHERE deleted_at IS NULL;

-- 1:1 con negocio
CREATE TABLE negocio.finanzas (
  negocio_id          uuid PRIMARY KEY REFERENCES negocio.negocios(id) ON DELETE CASCADE ON UPDATE RESTRICT,
  capital             numeric(12,2) NOT NULL CHECK (capital >= 0),
  presupuesto_mensual numeric(12,2) NOT NULL CHECK (presupuesto_mensual >= 0),
  objetivo            negocio.objetivo NOT NULL,
  updated_at          timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT ck_presupuesto_le_capital CHECK (presupuesto_mensual <= capital)   -- HU-007
);

-- 1:1 con negocio
CREATE TABLE negocio.zonas (
  negocio_id        uuid PRIMARY KEY REFERENCES negocio.negocios(id) ON DELETE CASCADE ON UPDATE RESTRICT,
  lat               numeric(9,6),
  lng               numeric(9,6),
  radio_km          numeric(4,1) NOT NULL CHECK (radio_km BETWEEN 0.5 AND 10),  -- HU-008
  distrito_respaldo varchar(80),
  updated_at        timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT ck_zona_ubicacion CHECK ((lat IS NOT NULL AND lng IS NOT NULL) OR distrito_respaldo IS NOT NULL)
);

-- Meta del plan aprobado (llega por evento PlanAprobado) para el seguimiento HU-019
CREATE TABLE negocio.metas_plan (
  plan_id         uuid PRIMARY KEY,                 -- ref. lógica a inteligencia.planes
  negocio_id      uuid NOT NULL REFERENCES negocio.negocios(id) ON DELETE CASCADE,
  pedidos_meta    integer NOT NULL CHECK (pedidos_meta > 0),
  inicio          date NOT NULL,
  fin             date NOT NULL,
  inversion_total numeric(12,2) NOT NULL CHECK (inversion_total >= 0),
  CHECK (fin > inicio)
);
CREATE INDEX ix_metas_negocio ON negocio.metas_plan (negocio_id);

CREATE TABLE negocio.ventas (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  negocio_id  uuid NOT NULL REFERENCES negocio.negocios(id)  ON DELETE CASCADE  ON UPDATE RESTRICT,
  producto_id uuid          REFERENCES negocio.productos(id) ON DELETE SET NULL ON UPDATE RESTRICT,
  plan_id     uuid,                                  -- ref. lógica
  monto       numeric(10,2) NOT NULL CHECK (monto > 0),  -- HU-019 esc. 3
  fecha       date NOT NULL DEFAULT current_date,
  created_at  timestamptz NOT NULL DEFAULT now(),
  deleted_at  timestamptz
);
CREATE INDEX ix_ventas_negocio_fecha ON negocio.ventas (negocio_id, fecha DESC);

CREATE TABLE negocio.eventos_procesados (
  event_id     uuid PRIMARY KEY,
  procesado_at timestamptz NOT NULL DEFAULT now()
);

-- Catálogo base de canales (HU-005)
INSERT INTO negocio.canales_venta (codigo, nombre) VALUES
  ('instagram', 'Instagram'), ('whatsapp', 'WhatsApp'), ('ferias', 'Ferias'), ('tienda', 'Tienda física'), ('delivery', 'Apps de delivery');

"""

DOWN = """
DROP TABLE IF EXISTS negocio.eventos_procesados, negocio.ventas, negocio.metas_plan, negocio.zonas, negocio.finanzas,
  negocio.productos, negocio.negocio_canales, negocio.canales_venta, negocio.negocios CASCADE;
DROP TYPE IF EXISTS negocio.objetivo;
DROP TYPE IF EXISTS negocio.antiguedad;
"""


def upgrade() -> None:
    op.execute(UP)


def downgrade() -> None:
    op.execute(DOWN)
