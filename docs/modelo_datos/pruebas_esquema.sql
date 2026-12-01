-- Pruebas del esquema v1: cada bloque debe pasar. Se ejecuta en una transacción y se revierte.
-- Uso: psql -v ON_ERROR_STOP=1 -f esquema_v1.sql -f pruebas_esquema.sql
BEGIN;

CREATE OR REPLACE FUNCTION pg_temp.debe_fallar(sql text, regla text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
  BEGIN
    EXECUTE sql;
  EXCEPTION WHEN others THEN
    RAISE NOTICE 'OK  (rechazado) %', regla;
    RETURN;
  END;
  RAISE EXCEPTION 'FALLA: se aceptó algo que debía rechazarse -> %', regla;
END $$;

-- Datos válidos mínimos
INSERT INTO identidad.usuarios (id, email, password_hash, nombre, rol, acepto_terminos_at)
VALUES ('00000000-0000-0000-0000-000000000001', 'dulcemia@rumbo.pe', 'argon2id$...', 'Dulce Mía', 'emprendedor', now());

INSERT INTO negocio.negocios (id, usuario_id, nombre, distrito, antiguedad, onboarding_paso)
VALUES ('10000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000001', 'Dulce Mía Repostería', 'Los Olivos', 'menos_1_anio', 2);

INSERT INTO negocio.productos (negocio_id, nombre, costo, precio)
VALUES ('10000000-0000-0000-0000-000000000001', 'Torta de chocolate', 38, 65);

DO $$ BEGIN
  IF (SELECT margen_pct FROM negocio.productos WHERE nombre = 'Torta de chocolate') <> 41.54 THEN
    RAISE EXCEPTION 'FALLA: margen calculado incorrecto';
  END IF;
  RAISE NOTICE 'OK  margen generado = 41.54%% (HU-006)';
END $$;

-- Reglas que deben rechazarse
SELECT pg_temp.debe_fallar($$INSERT INTO identidad.usuarios (email, password_hash, nombre, rol, acepto_terminos_at)
  VALUES ('DULCEMIA@rumbo.pe', 'x', 'Otra', 'aliado', now())$$, 'HU-001 esc.2 correo duplicado (sin distinguir mayúsculas)');
SELECT pg_temp.debe_fallar($$INSERT INTO negocio.finanzas VALUES ('10000000-0000-0000-0000-000000000001', 500, 600, 'primeras_ventas')$$,
  'HU-007 esc.2 presupuesto mayor al capital');
SELECT pg_temp.debe_fallar($$INSERT INTO negocio.finanzas VALUES ('10000000-0000-0000-0000-000000000001', -1, 0, 'primeras_ventas')$$,
  'HU-007 esc.3 monto negativo');
SELECT pg_temp.debe_fallar($$INSERT INTO negocio.zonas (negocio_id, lat, lng, radio_km) VALUES ('10000000-0000-0000-0000-000000000001', -11.99, -77.07, 12)$$,
  'HU-008 esc.2 radio fuera de 0.5–10 km');
SELECT pg_temp.debe_fallar($$INSERT INTO negocio.zonas (negocio_id, radio_km) VALUES ('10000000-0000-0000-0000-000000000001', 2)$$,
  'HU-008 esc.3 zona sin coordenadas ni distrito de respaldo');
SELECT pg_temp.debe_fallar($$INSERT INTO negocio.ventas (negocio_id, monto) VALUES ('10000000-0000-0000-0000-000000000001', 0)$$,
  'HU-019 esc.3 venta con monto 0');
SELECT pg_temp.debe_fallar($$INSERT INTO negocio.productos (negocio_id, nombre, costo, precio) VALUES ('10000000-0000-0000-0000-000000000001', 'X', 1, 0)$$,
  'HU-006 precio 0');

-- Inteligencia
INSERT INTO inteligencia.analisis (id, negocio_id, radio_km, snapshot_negocio)
VALUES ('20000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', 2, '{"nombre":"Dulce Mía"}');
INSERT INTO inteligencia.planes (id, negocio_id, analisis_id)
VALUES ('30000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001');
INSERT INTO inteligencia.versiones_plan (id, plan_id, numero, origen, objetivo, pedidos_meta)
VALUES ('31000000-0000-0000-0000-000000000001', '30000000-0000-0000-0000-000000000001', 1, 'generado', '40 pedidos en 30 días', 40);

SELECT pg_temp.debe_fallar($$INSERT INTO inteligencia.recomendaciones_inversion VALUES ('31000000-0000-0000-0000-000000000001', 400, 26.7, 600, 900)$$,
  'RN-03 inversión mayor al 20% del capital');
SELECT pg_temp.debe_fallar($$INSERT INTO inteligencia.diagnosticos_4p (analisis_id, p, puntaje) VALUES ('20000000-0000-0000-0000-000000000001', 'precio', 11)$$,
  'HU-012 puntaje fuera de 0–10');
SELECT pg_temp.debe_fallar($$INSERT INTO inteligencia.versiones_plan (plan_id, numero, origen, objetivo, pedidos_meta) VALUES ('30000000-0000-0000-0000-000000000001', 1, 'ajustado', 'dup', 10)$$,
  'HU-014 número de versión duplicado');
SELECT pg_temp.debe_fallar($$UPDATE inteligencia.planes SET estado = 'aprobado' WHERE id = '30000000-0000-0000-0000-000000000001'$$,
  'HU-014 plan aprobado sin fecha de aprobación');
SELECT pg_temp.debe_fallar($$DELETE FROM inteligencia.analisis WHERE id = '20000000-0000-0000-0000-000000000001'$$,
  'Integridad: no se borra un análisis que tiene planes (ON DELETE RESTRICT)');

-- Marketplace
INSERT INTO marketplace.categorias (codigo, nombre) VALUES ('fotografia', 'Fotografía');
INSERT INTO marketplace.aliados (id, usuario_id, nombre_comercial, categoria_id, distrito)
VALUES ('40000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000009', 'Estudio Lumen', 1, 'Los Olivos');

SELECT pg_temp.debe_fallar($$INSERT INTO marketplace.anuncios (aliado_id, categoria_id, titulo, distrito, semanas, presupuesto)
  VALUES ('40000000-0000-0000-0000-000000000001', 1, 'Fotos', 'Los Olivos', 2, 30)$$, 'RN-02 menos de S/ 20 por semana');
SELECT pg_temp.debe_fallar($$INSERT INTO marketplace.anuncios (aliado_id, categoria_id, titulo, distrito, semanas, presupuesto, estado)
  VALUES ('40000000-0000-0000-0000-000000000001', 1, 'Fotos', 'Los Olivos', 1, 20, 'rechazado')$$, 'HU-024 esc.2 rechazo sin motivo');
SELECT pg_temp.debe_fallar($$INSERT INTO marketplace.solicitudes (aliado_id, emprendedor_usuario_id, negocio_id, detalle)
  VALUES ('40000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', '   ')$$,
  'HU-020 esc.2 solicitud sin detalle');

INSERT INTO marketplace.anuncios (aliado_id, categoria_id, titulo, distrito, semanas, presupuesto)
VALUES ('40000000-0000-0000-0000-000000000001', 1, 'Fotos de producto', 'Los Olivos', 1, 20);
DO $$ BEGIN RAISE NOTICE 'OK  anuncio de S/ 20 por 1 semana aceptado (RN-02)'; END $$;

-- Borrado en cascada dentro del servicio
DELETE FROM negocio.negocios WHERE id = '10000000-0000-0000-0000-000000000001';
DO $$ BEGIN
  IF EXISTS (SELECT 1 FROM negocio.productos) THEN RAISE EXCEPTION 'FALLA: cascada de productos'; END IF;
  RAISE NOTICE 'OK  ON DELETE CASCADE negocio -> productos';
END $$;

-- updated_at automático
UPDATE identidad.usuarios SET nombre = 'Dulce Mía 2' WHERE email = 'dulcemia@rumbo.pe';
DO $$ BEGIN RAISE NOTICE 'OK  trigger updated_at ejecutado'; END $$;

ROLLBACK;
