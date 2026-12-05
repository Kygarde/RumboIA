-- =====================================================================
-- RUMBO · Esquema de referencia v1 (Iteración 1B) · PostgreSQL 16
-- Un esquema por servicio (database-per-service lógico en un proyecto Neon).
-- Reglas:
--   * PK UUID v4 (gen_random_uuid) en entidades; BIGINT IDENTITY en tablas de alto volumen.
--   * FK solo DENTRO del mismo esquema. Entre servicios: referencia lógica por UUID (sin FK).
--   * Auditoría: created_at, updated_at y deleted_at (borrado lógico) donde aplica.
--   * Las migraciones reales se generan con Alembic por servicio en la Iteración 2.
-- =====================================================================

CREATE EXTENSION IF NOT EXISTS citext;

-- Función común para mantener updated_at
CREATE OR REPLACE FUNCTION public.set_updated_at() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at := now();
  RETURN NEW;
END $$;

-- =====================================================================
-- 1. svc-identidad
-- =====================================================================
CREATE SCHEMA identidad;

CREATE TYPE identidad.rol_usuario    AS ENUM ('emprendedor', 'aliado', 'admin');
CREATE TYPE identidad.estado_usuario AS ENUM ('activo', 'bloqueado', 'eliminado');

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
-- Email único solo entre cuentas no eliminadas (permite re-registro tras borrado lógico)
CREATE UNIQUE INDEX ux_usuarios_email_vivo ON identidad.usuarios (email) WHERE deleted_at IS NULL;
CREATE INDEX ix_usuarios_rol_estado ON identidad.usuarios (rol, estado);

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
-- HU-002: contar fallos por email en los últimos 15 min
CREATE INDEX ix_intentos_email_fecha ON identidad.intentos_login (email, created_at DESC);

CREATE TABLE identidad.eventos_procesados (
  event_id     uuid PRIMARY KEY,
  procesado_at timestamptz NOT NULL DEFAULT now()
);

-- =====================================================================
-- 2. svc-negocio
-- =====================================================================
CREATE SCHEMA negocio;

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
  estrategia_principal varchar(160),                -- Iteración 4A: texto de la sugerencia de refuerzo (HU-019 esc. 2)
  aprobado_at     timestamptz NOT NULL DEFAULT now(),  -- Iteración 4A: la meta vigente es la última aprobada
  CHECK (fin > inicio)
);
CREATE INDEX ix_metas_negocio ON negocio.metas_plan (negocio_id);
CREATE INDEX ix_metas_negocio_aprobado ON negocio.metas_plan (negocio_id, aprobado_at DESC);

-- Iteración 4A: inversión del cronograma por semana (KPI «Inversión a la fecha»). Tabla aparte en lugar de un arreglo
CREATE TABLE negocio.metas_semana (
  plan_id   uuid     NOT NULL REFERENCES negocio.metas_plan(plan_id) ON DELETE CASCADE,
  semana    smallint NOT NULL CHECK (semana BETWEEN 1 AND 4),
  inversion numeric(12,2) NOT NULL CHECK (inversion >= 0),
  PRIMARY KEY (plan_id, semana)
);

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
CREATE INDEX ix_ventas_plan ON negocio.ventas (plan_id, fecha) WHERE deleted_at IS NULL;   -- Iteración 4A: avance del plan

CREATE TABLE negocio.eventos_procesados (
  event_id     uuid PRIMARY KEY,
  procesado_at timestamptz NOT NULL DEFAULT now()
);

-- =====================================================================
-- 3. svc-inteligencia
-- =====================================================================
CREATE SCHEMA inteligencia;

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
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  negocio_id      uuid NOT NULL,                     -- ref. lógica
  usuario_id      uuid NOT NULL,                     -- ref. lógica: dueño (anti-IDOR). Iteración 3C
  analisis_id     uuid NOT NULL REFERENCES inteligencia.analisis(id) ON DELETE RESTRICT,
  estado          inteligencia.estado_plan NOT NULL DEFAULT 'borrador',
  version_actual  smallint NOT NULL DEFAULT 0 CHECK (version_actual >= 0),   -- 0 = la primera versión se está generando
  generando_desde timestamptz,                       -- generación asíncrona (HU-013 esc. 3: demora > 60 s)
  error_codigo    varchar(20),                       -- PLN-IA si la IA falla dos veces
  aprobado_at     timestamptz,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now(),
  CHECK ((estado = 'aprobado') = (aprobado_at IS NOT NULL) OR estado = 'archivado')
);
CREATE INDEX ix_planes_negocio_estado ON inteligencia.planes (negocio_id, estado);
CREATE UNIQUE INDEX ux_planes_analisis ON inteligencia.planes (analisis_id);                  -- un plan por análisis
CREATE INDEX ix_planes_usuario_fecha ON inteligencia.planes (usuario_id, created_at DESC);     -- «plan actual»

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
  canal          varchar(60) NOT NULL DEFAULT 'Otros',  -- dónde se gasta; la inversión se agrupa por canal (HU-015)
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

-- =====================================================================
-- 4. svc-marketplace
-- =====================================================================
CREATE SCHEMA marketplace;

CREATE TYPE marketplace.estado_solicitud AS ENUM ('pendiente', 'respondida', 'aceptada', 'rechazada', 'cerrada', 'cancelada');
CREATE TYPE marketplace.estado_comision  AS ENUM ('pendiente', 'cobrada', 'anulada');
CREATE TYPE marketplace.estado_anuncio   AS ENUM ('borrador', 'en_revision', 'activo', 'rechazado', 'finalizado');
CREATE TYPE marketplace.tipo_interaccion AS ENUM ('impresion', 'clic');

CREATE TABLE marketplace.categorias (
  id     smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  codigo varchar(30) NOT NULL UNIQUE,
  nombre varchar(60) NOT NULL
);

-- Parámetros de negocio versionados (RN-01, RN-02)
CREATE TABLE marketplace.reglas_negocio (
  clave          varchar(40)   NOT NULL,
  valor          numeric(12,2) NOT NULL,
  vigente_desde  timestamptz   NOT NULL DEFAULT now(),
  PRIMARY KEY (clave, vigente_desde)
);

CREATE TABLE marketplace.aliados (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  usuario_id      uuid NOT NULL,                     -- ref. lógica
  nombre_comercial varchar(120) NOT NULL,
  categoria_id    smallint NOT NULL REFERENCES marketplace.categorias(id) ON DELETE RESTRICT,
  distrito        varchar(80) NOT NULL,
  descripcion     text,
  logo_url        varchar(500),
  calificacion    numeric(2,1) CHECK (calificacion BETWEEN 0 AND 5),
  activo          boolean NOT NULL DEFAULT true,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now(),
  deleted_at      timestamptz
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

-- Iteración 4B (ADR-023): copia mínima del negocio del emprendedor, armada desde OnboardingCompletado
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
  emprendedor_usuario_id uuid NOT NULL,              -- ref. lógica
  negocio_id             uuid NOT NULL,              -- ref. lógica
  detalle                text NOT NULL CHECK (length(trim(detalle)) > 0),   -- HU-020 esc. 2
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
CREATE INDEX ix_respuestas_solicitud ON marketplace.respuestas (solicitud_id);

CREATE TABLE marketplace.trabajos (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  solicitud_id uuid NOT NULL UNIQUE REFERENCES marketplace.solicitudes(id) ON DELETE RESTRICT,
  monto        numeric(10,2) NOT NULL CHECK (monto > 0),
  cerrado_at   timestamptz NOT NULL DEFAULT now()
);

-- El % se copia al momento del cierre: si la regla cambia, el histórico no se altera
CREATE TABLE marketplace.comisiones (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  trabajo_id uuid NOT NULL UNIQUE REFERENCES marketplace.trabajos(id) ON DELETE RESTRICT,
  porcentaje numeric(5,2)  NOT NULL CHECK (porcentaje BETWEEN 0 AND 100),
  monto      numeric(10,2) NOT NULL CHECK (monto >= 0),
  estado     marketplace.estado_comision NOT NULL DEFAULT 'pendiente',
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_comisiones_fecha ON marketplace.comisiones (created_at DESC);   -- A-07

CREATE TABLE marketplace.anuncios (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aliado_id      uuid NOT NULL REFERENCES marketplace.aliados(id)    ON DELETE CASCADE,
  categoria_id   smallint NOT NULL REFERENCES marketplace.categorias(id) ON DELETE RESTRICT,
  titulo         varchar(80) NOT NULL,
  distrito       varchar(80) NOT NULL,
  semanas        smallint NOT NULL CHECK (semanas BETWEEN 1 AND 8),
  presupuesto    numeric(10,2) NOT NULL,
  estado         marketplace.estado_anuncio NOT NULL DEFAULT 'borrador',
  motivo_rechazo text,
  aprobado_por   uuid,                               -- ref. lógica a identidad.usuarios (admin)
  inicia_at      timestamptz,
  termina_at     timestamptz,
  revisado_at    timestamptz,                        -- 4B: aviso al aliado en su panel (HU-024 esc. 1)
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT ck_rn02_minimo_semanal CHECK (presupuesto >= 20 * semanas),  -- RN-02: S/ 20 por semana
  CHECK (estado <> 'rechazado' OR motivo_rechazo IS NOT NULL),       -- HU-024 esc. 2
  CHECK (termina_at IS NULL OR termina_at > inicia_at)
);
CREATE INDEX ix_anuncios_activos ON marketplace.anuncios (categoria_id, distrito, termina_at) WHERE estado = 'activo';
CREATE INDEX ix_anuncios_estado ON marketplace.anuncios (estado);

CREATE TABLE marketplace.anuncio_interacciones (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  anuncio_id uuid NOT NULL REFERENCES marketplace.anuncios(id) ON DELETE CASCADE,
  tipo       marketplace.tipo_interaccion NOT NULL,
  usuario_id uuid,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_interacciones_anuncio_tipo ON marketplace.anuncio_interacciones (anuncio_id, tipo);   -- A-08

CREATE TABLE marketplace.eventos_procesados (
  event_id     uuid PRIMARY KEY,
  procesado_at timestamptz NOT NULL DEFAULT now()
);

-- =====================================================================
-- 5. svc-telemetria
-- =====================================================================
CREATE SCHEMA telemetria;

CREATE TABLE telemetria.eventos (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  event_id       uuid NOT NULL UNIQUE,               -- idempotencia: un evento se guarda una sola vez
  tipo           varchar(60) NOT NULL,
  productor      varchar(30) NOT NULL,
  usuario_id     uuid,
  rol            varchar(20),
  correlation_id uuid,
  payload        jsonb NOT NULL DEFAULT '{}'::jsonb,  -- sin datos personales (RNF-09)
  duracion_ms    integer,
  ocurrido_at    timestamptz NOT NULL,
  created_at     timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_eventos_tipo_fecha    ON telemetria.eventos (tipo, ocurrido_at DESC);   -- embudo A-01..A-08
CREATE INDEX ix_eventos_usuario_fecha ON telemetria.eventos (usuario_id, ocurrido_at);  -- A-02 (tiempo hasta 1er plan)

CREATE TABLE telemetria.requests_log (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  servicio       varchar(30)  NOT NULL,
  metodo         varchar(8)   NOT NULL,
  ruta_plantilla varchar(120) NOT NULL,             -- /api/v1/planes/{id}, nunca con IDs reales
  status         smallint     NOT NULL,
  duracion_ms    integer      NOT NULL CHECK (duracion_ms >= 0),
  es_ruta_ia     boolean      NOT NULL DEFAULT false,
  correlation_id uuid,
  created_at     timestamptz  NOT NULL DEFAULT now()
);
CREATE INDEX ix_requests_fecha  ON telemetria.requests_log (created_at DESC);          -- A-09 p95
CREATE INDEX ix_requests_status ON telemetria.requests_log (status, created_at DESC);  -- A-11

-- =====================================================================
-- Triggers de updated_at
-- =====================================================================
DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'identidad.usuarios', 'negocio.negocios', 'negocio.productos', 'negocio.finanzas', 'negocio.zonas',
    'inteligencia.planes', 'marketplace.aliados', 'marketplace.solicitudes', 'marketplace.anuncios'
  ] LOOP
    EXECUTE format('CREATE TRIGGER trg_updated_at BEFORE UPDATE ON %s FOR EACH ROW EXECUTE FUNCTION public.set_updated_at()', t);
  END LOOP;
END $$;
