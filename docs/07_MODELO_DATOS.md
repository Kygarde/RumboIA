# 07 · Modelo de Datos

Proyecto **Rumbo** · Iteración 1B · Motor: PostgreSQL 16 (Neon) · Estado: **pendiente de VISTO BUENO**

- Script de referencia: `modelo_datos/esquema_v1.sql`.
- Pruebas: `modelo_datos/pruebas_esquema.sql` (**18 de 18 pasan** en PostgreSQL 16).
- Diagramas ER: `modelo_datos/er_<servicio>.png`. Se generan desde la base real con `generar_er.py`, así que no pueden desalinearse del SQL.

## 1. Principios
| Principio | Aplicación |
|---|---|
| Base de datos por servicio | Un esquema por servicio en el mismo proyecto Neon. Cada servicio se conecta con un usuario de BD con permisos **solo sobre su esquema** |
| Llaves primarias | UUID v4 (`gen_random_uuid()`) en entidades: no son adivinables (ayuda contra IDOR). `BIGINT IDENTITY` en tablas de alto volumen (`intentos_login`, `llamadas_ia`, `anuncio_interacciones`, `eventos`, `requests_log`) |
| Integridad referencial | FK con `ON DELETE` explícito **dentro** de cada esquema. Entre servicios, referencia lógica por UUID (sin FK) y consistencia por eventos (`UsuarioEliminado`) |
| Normalización | 3FN. Los atributos multivaluados van en tablas propias (`negocio_canales`, `exportacion_secciones`). Los catálogos van en tablas (`canales_venta`, `categorias`) |
| Auditoría | `created_at` y `updated_at` (con trigger) en todas las entidades editables. `deleted_at` (borrado lógico) en usuarios, negocios, productos, ventas y aliados |
| Reglas en la BD | Las reglas críticas también son `CHECK` (defensa en profundidad): presupuesto ≤ capital, radio 0.5–10 km, puntaje 0–10, tope de inversión de 20% (RN-03), S/ 20 por semana (RN-02) y motivo de rechazo obligatorio |
| Migraciones | Alembic por servicio, versionadas y reversibles (`upgrade`/`downgrade`). El SQL de referencia es la meta de la Iteración 2 |
| Idempotencia | Tabla `eventos_procesados(event_id)` en cada servicio que consume eventos |

## 2. Desnormalizaciones justificadas
| Dónde | Qué | Por qué |
|---|---|---|
| `inteligencia.analisis.snapshot_negocio` (jsonb) | Copia de los datos del negocio al momento del análisis | Llega en el evento `OnboardingCompletado`. Hace el análisis reproducible aunque el negocio cambie y evita consultar a otro servicio |
| `inteligencia.posicionamientos.puntos` (jsonb) | Coordenadas de los competidores en la matriz | Se derivan de `competidores` al terminar el análisis. Guardarlas evita recalcular percentiles en cada vista y congela la matriz que vio el emprendedor (Iteración 3B) |
| `negocio.productos.margen_pct` | Columna generada almacenada | Depende solo de la misma fila (no rompe 3FN) y evita recalcular en cada lista |
| `marketplace.comisiones.porcentaje` | Copia del % vigente al cerrar el trabajo | Si RN-01 cambia, el histórico de comisiones no se altera |
| `telemetria.eventos.payload` (jsonb) | Contenido variable por tipo de evento | Las métricas filtran por `tipo` y `ocurrido_at` (indexados). El payload solo se lee al detallar |

## 3. Servicio por servicio

### 3.1 svc-identidad
![ER identidad](modelo_datos/er_identidad.png)

| Tabla | Propósito | Clave e índices relevantes |
|---|---|---|
| `usuarios` | Cuenta, rol y estado | Email único **solo entre cuentas vivas** (`citext`, índice parcial): permite volver a registrarse después de eliminar la cuenta |
| `sesiones` | JWT emitidos (por `jti`) para poder revocarlos (HU-004) | `jti` único; FK `CASCADE` |
| `intentos_login` | Bloqueo tras 5 fallos en 15 min (HU-002) | Índice `(email, created_at DESC)` |

### 3.2 svc-negocio
![ER negocio](modelo_datos/er_negocio.png)

| Tabla | Propósito | Clave e índices relevantes |
|---|---|---|
| `negocios` | Perfil y avance del onboarding (paso 0–4) | Único por `usuario_id` vivo |
| `canales_venta`, `negocio_canales` | ¿Dónde vende? (N:M normalizado) | PK compuesta |
| `productos` | Catálogo con margen generado | Índice parcial por negocio (solo vivos) |
| `finanzas`, `zonas` | 1:1 con el negocio (pasos 3 y 4) | `CHECK` presupuesto ≤ capital; radio 0.5–10; coordenadas o distrito de respaldo |
| `metas_plan`, `metas_semana` | Meta del plan aprobado (llega por `PlanAprobado`; la consume `negocio-worker` desde la 4A) y la inversión del cronograma por semana | PK = `plan_id`; la vigente es la de `aprobado_at` más reciente |
| `ventas` | Registro de ventas para el seguimiento (cada venta es un pedido del plan) | Índices `(negocio_id, fecha DESC)` y `(plan_id, fecha)` |

### 3.3 svc-inteligencia
![ER inteligencia](modelo_datos/er_inteligencia.png)

| Tabla | Propósito | Clave e índices relevantes |
|---|---|---|
| `analisis` | Una corrida de escaneo + análisis, con estado y fuente | Índice `(negocio_id, created_at DESC)` para «análisis actual» |
| `competidores` | Resultado del escaneo | Índice `(analisis_id, amenaza)` para el filtro del radar |
| `posicionamientos` | 1:1 con el análisis | — |
| `diagnosticos_4p`, `hallazgos` | Puntaje por P y hallazgos con evidencia | Único `(analisis_id, p)` |
| `promociones` | Sugerencias por análisis | — |
| `planes`, `versiones_plan` | El plan y su historial de ajustes y regeneraciones. `planes.usuario_id` (anti-IDOR), `generando_desde` y `error_codigo` (generación asíncrona) desde la 3C | Un plan por análisis (`ux_planes_analisis`); único `(plan_id, numero)`; índice por fecha para contar RN-04 |
| `estrategias`, `acciones` | Contenido de cada versión. `acciones.canal` agrupa la inversión por canal (3C) | `acciones.semana` 1–4 |
| `recomendaciones_inversion`, `distribucion_inversion` | Monto, % del capital (≤ 20) y reparto por canal | 1:1 con la versión |
| `exportaciones_megaprompt`, `exportacion_secciones` | Megaprompts generados (HU-017/018) | Índice `(usuario_id, created_at DESC)` |
| `llamadas_ia` | Costo, latencia y fallos de IA (A-10, A-12, RN-04) | Índice por fecha |

### 3.4 svc-marketplace
![ER marketplace](modelo_datos/er_marketplace.png)

| Tabla | Propósito | Clave e índices relevantes |
|---|---|---|
| `categorias`, `aliados`, `servicios` | Oferta del marketplace. El aliado nuevo nace de `UsuarioRegistrado`; `activo` cambia con `UsuarioEstadoCambiado` (HU-024) | Índice parcial por categoría y distrito (solo activos) |
| `clientes` | Copia mínima del negocio del emprendedor (nombre, distrito, rubro) desde `OnboardingCompletado` (ADR-023) | PK `usuario_id`: un negocio por emprendedor |
| `solicitudes`, `respuestas` | Cotizaciones (HU-020/021) | Índices por aliado+estado y por emprendedor |
| `trabajos`, `comisiones` | Cierre y comisión (RN-01) | Un trabajo por solicitud y una comisión por trabajo (`UNIQUE`) |
| `reglas_negocio` | Valores vigentes de RN-01 y RN-02 con historial | PK `(clave, vigente_desde)` |
| `anuncios`, `anuncio_interacciones` | Anuncios, revisión del admin (`revisado_at`) y CTR (A-08) | Índice parcial de activos por categoría y distrito; `CHECK` de RN-02 y del motivo de rechazo |

### 3.5 svc-telemetria
![ER telemetría](modelo_datos/er_telemetria.png)

| Tabla | Propósito | Clave e índices relevantes |
|---|---|---|
| `eventos` | Todos los eventos del sistema, una sola vez | `event_id` único (idempotencia); índices por tipo+fecha y usuario+fecha |
| `requests_log` | Latencia y status por request (A-09, A-11) | Ruta como plantilla (`/planes/{id}`): sin IDs reales |

## 4. Datos semilla deterministas (Iteración 2)
- **Catálogos:** canales de venta y categorías de aliados.
- **Cuentas de prueba:** 1 por rol (emprendedor, aliado y admin). Las contraseñas van en `.env.example`.
- **Negocio de ejemplo:** «Dulce Mía Repostería» (Los Olivos) con los 3 productos de las pantallas.
- **Dataset semilla de competencia:** 30 negocios ficticios de Lima Norte con precio y calificación (respaldo de ADR-013).
- **Aliados de ejemplo:** 6, con 1 anuncio activo.
- **Reglas iniciales:** `comision_pct = 10` y `anuncio_min_semana = 20`.

Todos los UUID del seed son fijos: así, el QA del PO siempre ve los mismos datos.
