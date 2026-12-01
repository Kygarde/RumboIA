"""Esquema inicial de svc-inteligencia (docs/modelo_datos/esquema_v1.sql, sección 3).
Incluye las tablas del plan (Iteración 3C) para no partir el esquema en varias migraciones.

Revision ID: 0001
Revises:
"""
from alembic import op

revision = "0001"
down_revision = None

UP = """
CREATE TYPE inteligencia.estado_analisis AS ENUM ('pendiente', 'escaneando', 'analizando', 'completado', 'fallido');
CREATE TYPE inteligencia.fuente_datos    AS ENUM ('maps_grounding', 'dataset_semilla');
CREATE TYPE inteligencia.nivel_amenaza   AS ENUM ('alta', 'media', 'baja');
CREATE TYPE inteligencia.cuadrante       AS ENUM ('premium', 'valor', 'economico', 'riesgo');
CREATE TYPE inteligencia.p_marketing     AS ENUM ('producto', 'precio', 'plaza', 'promocion');
CREATE TYPE inteligencia.estado_plan     AS ENUM ('borrador', 'aprobado', 'archivado');
CREATE TYPE inteligencia.origen_version  AS ENUM ('generado', 'ajustado', 'regenerado');
CREATE TYPE inteligencia.tipo_promocion  AS ENUM ('precio', 'temporada', 'clientes_nuevos');
CREATE TYPE inteligencia.ia_destino      AS ENUM ('generico', 'chatgpt', 'gemini', 'claude');
CREATE TYPE inteligencia.seccion_prompt  AS ENUM ('perfil', 'posicionamiento', 'analisis_4p', 'plan', 'presupuesto');
CREATE TYPE inteligencia.tipo_llamada_ia AS ENUM ('escaneo', 'posicionamiento', 'diagnostico', 'plan', 'promociones', 'megaprompt');

CREATE TABLE inteligencia.analisis (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  negocio_id       uuid NOT NULL,                    -- ref. lógica
  usuario_id       uuid NOT NULL,                    -- ref. lógica: dueño (anti-IDOR sin consultar a svc-negocio)
  estado           inteligencia.estado_analisis NOT NULL DEFAULT 'pendiente',
  etapa            smallint NOT NULL DEFAULT 0 CHECK (etapa BETWEEN 0 AND 4),   -- etapas terminadas (pantalla 08)
  intentos         smallint NOT NULL DEFAULT 0 CHECK (intentos >= 0),
  fuente           inteligencia.fuente_datos,
  radio_km         numeric(4,1) NOT NULL,
  -- Desnormalización justificada: copia inmutable de los datos de entrada que llegaron
  -- en el evento OnboardingCompletado (event-carried state transfer). Permite reproducir
  -- el análisis aunque el negocio cambie después, sin consultar a svc-negocio.
  snapshot_negocio jsonb NOT NULL,
  error_codigo     varchar(20),
  iniciado_at      timestamptz,
  completado_at    timestamptz,
  created_at       timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_analisis_negocio_fecha ON inteligencia.analisis (negocio_id, created_at DESC);
CREATE INDEX ix_analisis_usuario_fecha ON inteligencia.analisis (usuario_id, created_at DESC);   -- «análisis actual»

CREATE TABLE inteligencia.competidores (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  analisis_id     uuid NOT NULL REFERENCES inteligencia.analisis(id) ON DELETE CASCADE ON UPDATE RESTRICT,
  nombre          varchar(160) NOT NULL,
  lat             numeric(9,6),
  lng             numeric(9,6),
  distancia_km    numeric(5,2) NOT NULL CHECK (distancia_km >= 0),
  precio_promedio numeric(10,2),
  calificacion    numeric(2,1) CHECK (calificacion BETWEEN 0 AND 5),
  num_resenas     integer CHECK (num_resenas >= 0),
  amenaza         inteligencia.nivel_amenaza NOT NULL,
  fuente_ref      varchar(255)
);
CREATE INDEX ix_competidores_analisis_amenaza ON inteligencia.competidores (analisis_id, amenaza);   -- HU-010 filtro

CREATE TABLE inteligencia.posicionamientos (
  analisis_id    uuid PRIMARY KEY REFERENCES inteligencia.analisis(id) ON DELETE CASCADE,
  x_precio       numeric(5,2) NOT NULL CHECK (x_precio BETWEEN 0 AND 100),
  y_calidad      numeric(5,2) NOT NULL CHECK (y_calidad BETWEEN 0 AND 100),
  cuadrante      inteligencia.cuadrante NOT NULL,
  lectura        text NOT NULL,
  es_referencial boolean NOT NULL DEFAULT false,     -- HU-011 esc. 3
  puntos         jsonb NOT NULL DEFAULT '[]'          -- [[x, y], ...] de los competidores: derivado, se guarda para no recalcular
);

CREATE TABLE inteligencia.diagnosticos_4p (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  analisis_id uuid NOT NULL REFERENCES inteligencia.analisis(id) ON DELETE CASCADE,
  p           inteligencia.p_marketing NOT NULL,
  puntaje     smallint NOT NULL CHECK (puntaje BETWEEN 0 AND 10),
  UNIQUE (analisis_id, p)
);

CREATE TABLE inteligencia.hallazgos (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  diagnostico_id uuid NOT NULL REFERENCES inteligencia.diagnosticos_4p(id) ON DELETE CASCADE,
  texto          text NOT NULL,
  evidencia      text NOT NULL                       -- HU-012 esc. 2: cita el dato comparado
);
CREATE INDEX ix_hallazgos_diag ON inteligencia.hallazgos (diagnostico_id);

CREATE TABLE inteligencia.promociones (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  analisis_id        uuid NOT NULL REFERENCES inteligencia.analisis(id) ON DELETE CASCADE,
  titulo             varchar(120) NOT NULL,
  justificacion      text NOT NULL,
  tipo               inteligencia.tipo_promocion NOT NULL,
  costo_estimado     numeric(10,2) NOT NULL CHECK (costo_estimado >= 0),
  basada_en_resenas  boolean NOT NULL DEFAULT false
);
CREATE INDEX ix_promociones_analisis ON inteligencia.promociones (analisis_id);

CREATE TABLE inteligencia.planes (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  negocio_id     uuid NOT NULL,                      -- ref. lógica
  analisis_id    uuid NOT NULL REFERENCES inteligencia.analisis(id) ON DELETE RESTRICT,
  estado         inteligencia.estado_plan NOT NULL DEFAULT 'borrador',
  version_actual smallint NOT NULL DEFAULT 1,
  aprobado_at    timestamptz,
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now(),
  CHECK ((estado = 'aprobado') = (aprobado_at IS NOT NULL) OR estado = 'archivado')
);
CREATE INDEX ix_planes_negocio_estado ON inteligencia.planes (negocio_id, estado);

CREATE TABLE inteligencia.versiones_plan (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  plan_id       uuid NOT NULL REFERENCES inteligencia.planes(id) ON DELETE CASCADE,
  numero        smallint NOT NULL CHECK (numero >= 1),
  origen        inteligencia.origen_version NOT NULL,
  objetivo      text NOT NULL,
  pedidos_meta  integer NOT NULL CHECK (pedidos_meta > 0),
  motivo_ajuste text,                                -- HU-014 esc. 2
  created_at    timestamptz NOT NULL DEFAULT now(),
  UNIQUE (plan_id, numero)
);
-- RN-04: contar generaciones del día por plan
CREATE INDEX ix_versiones_plan_fecha ON inteligencia.versiones_plan (plan_id, created_at DESC);

CREATE TABLE inteligencia.estrategias (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version_id  uuid NOT NULL REFERENCES inteligencia.versiones_plan(id) ON DELETE CASCADE,
  p           inteligencia.p_marketing NOT NULL,
  descripcion text NOT NULL
);
CREATE INDEX ix_estrategias_version ON inteligencia.estrategias (version_id);

CREATE TABLE inteligencia.acciones (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version_id     uuid NOT NULL REFERENCES inteligencia.versiones_plan(id) ON DELETE CASCADE,
  estrategia_id  uuid REFERENCES inteligencia.estrategias(id) ON DELETE SET NULL,
  promocion_id   uuid REFERENCES inteligencia.promociones(id) ON DELETE SET NULL,   -- HU-016 esc. 2
  descripcion    text NOT NULL,
  semana         smallint NOT NULL CHECK (semana BETWEEN 1 AND 4),
  costo_estimado numeric(10,2) NOT NULL DEFAULT 0 CHECK (costo_estimado >= 0),
  completada     boolean NOT NULL DEFAULT false
);
CREATE INDEX ix_acciones_version_semana ON inteligencia.acciones (version_id, semana);

-- 1:1 con la versión del plan
CREATE TABLE inteligencia.recomendaciones_inversion (
  version_id   uuid PRIMARY KEY REFERENCES inteligencia.versiones_plan(id) ON DELETE CASCADE,
  monto_total  numeric(12,2) NOT NULL CHECK (monto_total >= 0),
  pct_capital  numeric(5,2)  NOT NULL CHECK (pct_capital BETWEEN 0 AND 20),   -- RN-03: tope 20%
  retorno_min  numeric(12,2) NOT NULL,
  retorno_max  numeric(12,2) NOT NULL,
  CHECK (retorno_max >= retorno_min)
);

CREATE TABLE inteligencia.distribucion_inversion (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version_id uuid NOT NULL REFERENCES inteligencia.recomendaciones_inversion(version_id) ON DELETE CASCADE,
  canal      varchar(60)   NOT NULL,
  monto      numeric(12,2) NOT NULL CHECK (monto >= 0),
  UNIQUE (version_id, canal)
);

CREATE TABLE inteligencia.exportaciones_megaprompt (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  plan_id      uuid NOT NULL REFERENCES inteligencia.planes(id)         ON DELETE RESTRICT,
  version_id   uuid NOT NULL REFERENCES inteligencia.versiones_plan(id) ON DELETE RESTRICT,
  usuario_id   uuid NOT NULL,                        -- ref. lógica
  ia_destino   inteligencia.ia_destino NOT NULL,
  tarea        varchar(120) NOT NULL,
  contenido_md text NOT NULL,
  palabras     integer NOT NULL CHECK (palabras > 0),
  created_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_export_usuario_fecha ON inteligencia.exportaciones_megaprompt (usuario_id, created_at DESC);   -- HU-018

-- Normaliza las secciones elegidas (evita un arreglo en una columna)
CREATE TABLE inteligencia.exportacion_secciones (
  exportacion_id uuid NOT NULL REFERENCES inteligencia.exportaciones_megaprompt(id) ON DELETE CASCADE,
  seccion        inteligencia.seccion_prompt NOT NULL,
  PRIMARY KEY (exportacion_id, seccion)
);

CREATE TABLE inteligencia.llamadas_ia (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  analisis_id uuid REFERENCES inteligencia.analisis(id) ON DELETE SET NULL,
  tipo        inteligencia.tipo_llamada_ia NOT NULL,
  modelo      varchar(60) NOT NULL,
  tokens_in   integer NOT NULL DEFAULT 0 CHECK (tokens_in >= 0),
  tokens_out  integer NOT NULL DEFAULT 0 CHECK (tokens_out >= 0),
  duracion_ms integer NOT NULL CHECK (duracion_ms >= 0),
  exito       boolean NOT NULL,
  error       varchar(255),
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_llamadas_fecha ON inteligencia.llamadas_ia (created_at DESC);   -- A-10, A-12

CREATE TABLE inteligencia.eventos_procesados (
  event_id     uuid PRIMARY KEY,
  procesado_at timestamptz NOT NULL DEFAULT now()
);
"""

DOWN = """
DROP TABLE IF EXISTS inteligencia.eventos_procesados, inteligencia.llamadas_ia, inteligencia.exportacion_secciones,
  inteligencia.exportaciones_megaprompt, inteligencia.distribucion_inversion, inteligencia.recomendaciones_inversion,
  inteligencia.acciones, inteligencia.estrategias, inteligencia.versiones_plan, inteligencia.planes, inteligencia.promociones,
  inteligencia.hallazgos, inteligencia.diagnosticos_4p, inteligencia.posicionamientos, inteligencia.competidores,
  inteligencia.analisis CASCADE;
DROP TYPE IF EXISTS inteligencia.tipo_llamada_ia, inteligencia.seccion_prompt, inteligencia.ia_destino, inteligencia.tipo_promocion,
  inteligencia.origen_version, inteligencia.estado_plan, inteligencia.p_marketing, inteligencia.cuadrante,
  inteligencia.nivel_amenaza, inteligencia.fuente_datos, inteligencia.estado_analisis;
"""


def upgrade() -> None:
    op.execute(UP)


def downgrade() -> None:
    op.execute(DOWN)
