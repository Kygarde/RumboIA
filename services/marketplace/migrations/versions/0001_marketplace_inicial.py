"""Iteración 4B · esquema inicial de svc-marketplace (HU-020 a HU-024). Base: docs/modelo_datos/esquema_v1.sql §4.
Cambios respecto del esquema v1:
- clientes: copia mínima del negocio del emprendedor (nombre, distrito, rubro), armada desde OnboardingCompletado.
  Así el marketplace sabe la zona para los anuncios y el nombre que ve el aliado sin leer la BD de svc-negocio.
- anuncios.revisado_at: cuándo el admin lo aprobó o rechazó (aviso al aliado en su panel, HU-024 esc. 1).
- Datos de referencia: 6 categorías y las reglas RN-01 (10%) y RN-02 (S/ 20 por semana).

Revision ID: 0001
"""
from alembic import op

revision = "0001"
down_revision = None

UP = """
CREATE TYPE marketplace.estado_solicitud AS ENUM ('pendiente', 'respondida', 'aceptada', 'rechazada', 'cerrada', 'cancelada');
CREATE TYPE marketplace.estado_comision  AS ENUM ('pendiente', 'cobrada', 'anulada');
CREATE TYPE marketplace.estado_anuncio   AS ENUM ('borrador', 'en_revision', 'activo', 'rechazado', 'finalizado');
CREATE TYPE marketplace.tipo_interaccion AS ENUM ('impresion', 'clic');

CREATE TABLE marketplace.categorias (
  id     smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  codigo varchar(30) NOT NULL UNIQUE,
  nombre varchar(60) NOT NULL
);

CREATE TABLE marketplace.reglas_negocio (
  clave          varchar(40)   NOT NULL,
  valor          numeric(12,2) NOT NULL,
  vigente_desde  timestamptz   NOT NULL DEFAULT now(),
  PRIMARY KEY (clave, vigente_desde)
);

CREATE TABLE marketplace.aliados (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  usuario_id       uuid NOT NULL,
  nombre_comercial varchar(120) NOT NULL,
  categoria_id     smallint NOT NULL REFERENCES marketplace.categorias(id) ON DELETE RESTRICT,
  distrito         varchar(80) NOT NULL,
  descripcion      text,
  logo_url         varchar(500),
  calificacion     numeric(2,1) CHECK (calificacion BETWEEN 0 AND 5),
  activo           boolean NOT NULL DEFAULT true,
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  deleted_at       timestamptz
);
CREATE UNIQUE INDEX ux_aliados_usuario_vivo ON marketplace.aliados (usuario_id) WHERE deleted_at IS NULL;
CREATE INDEX ix_aliados_categoria_distrito ON marketplace.aliados (categoria_id, distrito) WHERE activo AND deleted_at IS NULL;

CREATE TABLE marketplace.servicios (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aliado_id    uuid NOT NULL REFERENCES marketplace.aliados(id) ON DELETE CASCADE,
  nombre       varchar(120) NOT NULL,
  precio_desde numeric(10,2) NOT NULL CHECK (precio_desde >= 0),
  activo       boolean NOT NULL DEFAULT true
);
CREATE INDEX ix_servicios_aliado ON marketplace.servicios (aliado_id);

CREATE TABLE marketplace.clientes (
  usuario_id uuid PRIMARY KEY,
  negocio_id uuid NOT NULL,
  nombre     varchar(120) NOT NULL,
  distrito   varchar(80)  NOT NULL DEFAULT '',
  rubro      varchar(60),
  updated_at timestamptz  NOT NULL DEFAULT now()
);

CREATE TABLE marketplace.solicitudes (
  id                     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aliado_id              uuid NOT NULL REFERENCES marketplace.aliados(id) ON DELETE RESTRICT,
  emprendedor_usuario_id uuid NOT NULL,
  negocio_id             uuid NOT NULL,
  detalle                text NOT NULL CHECK (length(trim(detalle)) > 0),
  fecha_deseada          date,
  presupuesto            numeric(10,2) CHECK (presupuesto >= 0),
  estado                 marketplace.estado_solicitud NOT NULL DEFAULT 'pendiente',
  created_at             timestamptz NOT NULL DEFAULT now(),
  updated_at             timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_solicitudes_aliado_estado ON marketplace.solicitudes (aliado_id, estado);
CREATE INDEX ix_solicitudes_emprendedor   ON marketplace.solicitudes (emprendedor_usuario_id, created_at DESC);

CREATE TABLE marketplace.respuestas (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  solicitud_id    uuid NOT NULL REFERENCES marketplace.solicitudes(id) ON DELETE CASCADE,
  precio          numeric(10,2) NOT NULL CHECK (precio > 0),
  fecha_propuesta date,
  mensaje         text,
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_respuestas_solicitud ON marketplace.respuestas (solicitud_id, created_at DESC);

CREATE TABLE marketplace.trabajos (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  solicitud_id uuid NOT NULL UNIQUE REFERENCES marketplace.solicitudes(id) ON DELETE RESTRICT,
  monto        numeric(10,2) NOT NULL CHECK (monto > 0),
  cerrado_at   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE marketplace.comisiones (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  trabajo_id uuid NOT NULL UNIQUE REFERENCES marketplace.trabajos(id) ON DELETE RESTRICT,
  porcentaje numeric(5,2)  NOT NULL CHECK (porcentaje BETWEEN 0 AND 100),
  monto      numeric(10,2) NOT NULL CHECK (monto >= 0),
  estado     marketplace.estado_comision NOT NULL DEFAULT 'pendiente',
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_comisiones_fecha ON marketplace.comisiones (created_at DESC);

CREATE TABLE marketplace.anuncios (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aliado_id      uuid NOT NULL REFERENCES marketplace.aliados(id) ON DELETE CASCADE,
  categoria_id   smallint NOT NULL REFERENCES marketplace.categorias(id) ON DELETE RESTRICT,
  titulo         varchar(80) NOT NULL,
  distrito       varchar(80) NOT NULL,
  semanas        smallint NOT NULL CHECK (semanas BETWEEN 1 AND 8),
  presupuesto    numeric(10,2) NOT NULL,
  estado         marketplace.estado_anuncio NOT NULL DEFAULT 'borrador',
  motivo_rechazo text,
  aprobado_por   uuid,
  inicia_at      timestamptz,
  termina_at     timestamptz,
  revisado_at    timestamptz,
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT ck_rn02_minimo_semanal CHECK (presupuesto >= 20 * semanas),
  CHECK (estado <> 'rechazado' OR motivo_rechazo IS NOT NULL),
  CHECK (termina_at IS NULL OR termina_at > inicia_at)
);
CREATE INDEX ix_anuncios_activos ON marketplace.anuncios (categoria_id, distrito, termina_at) WHERE estado = 'activo';
CREATE INDEX ix_anuncios_estado ON marketplace.anuncios (estado);
CREATE INDEX ix_anuncios_aliado ON marketplace.anuncios (aliado_id, created_at DESC);

CREATE TABLE marketplace.anuncio_interacciones (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  anuncio_id uuid NOT NULL REFERENCES marketplace.anuncios(id) ON DELETE CASCADE,
  tipo       marketplace.tipo_interaccion NOT NULL,
  usuario_id uuid,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_interacciones_anuncio_tipo ON marketplace.anuncio_interacciones (anuncio_id, tipo);

CREATE TABLE marketplace.eventos_procesados (
  event_id     uuid PRIMARY KEY,
  procesado_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO marketplace.categorias (codigo, nombre) VALUES
  ('fotografia', 'Fotografía'), ('diseno', 'Diseño'), ('delivery', 'Delivery'),
  ('empaques', 'Empaques'), ('imprenta', 'Imprenta'), ('otros', 'Otros servicios');
INSERT INTO marketplace.reglas_negocio (clave, valor, vigente_desde) VALUES
  ('comision_pct', 10, '2026-12-01'), ('anuncio_minimo_semanal', 20, '2026-12-01');
"""

DOWN = """
DROP TABLE IF EXISTS marketplace.eventos_procesados, marketplace.anuncio_interacciones, marketplace.anuncios,
  marketplace.comisiones, marketplace.trabajos, marketplace.respuestas, marketplace.solicitudes, marketplace.clientes,
  marketplace.servicios, marketplace.aliados, marketplace.reglas_negocio, marketplace.categorias;
DROP TYPE IF EXISTS marketplace.tipo_interaccion, marketplace.estado_anuncio, marketplace.estado_comision, marketplace.estado_solicitud;
"""


def upgrade() -> None:
    op.execute(UP)


def downgrade() -> None:
    op.execute(DOWN)
