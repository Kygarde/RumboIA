# -*- coding: utf-8 -*-
"""Documentos de la Iteración 1B: 06_ARQUITECTURA, 07_MODELO_DATOS, 08_PLAN_ITERACIONES_Y_PRUEBAS
y datos de la Matriz de Trazabilidad v1."""
import importlib.util, os
from datos_backlog import HU

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("contratos", os.path.join(AQUI, "..", "..", "contracts", "_fuente", "generar_contratos.py"))
contratos = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(contratos)

# ---------------------------------------------------------------- Trazabilidad
TABLAS = {
 "HU-001": "identidad.usuarios", "HU-002": "identidad.usuarios, identidad.sesiones, identidad.intentos_login",
 "HU-003": "identidad.sesiones (+ verificación de propiedad en cada servicio)", "HU-004": "identidad.sesiones",
 "HU-005": "negocio.negocios, negocio.negocio_canales, negocio.canales_venta", "HU-006": "negocio.productos",
 "HU-007": "negocio.finanzas", "HU-008": "negocio.zonas", "HU-009": "inteligencia.analisis, inteligencia.competidores, inteligencia.llamadas_ia",
 "HU-010": "inteligencia.competidores", "HU-011": "inteligencia.posicionamientos",
 "HU-012": "inteligencia.diagnosticos_4p, inteligencia.hallazgos", "HU-013": "inteligencia.planes, inteligencia.versiones_plan, inteligencia.estrategias, inteligencia.acciones",
 "HU-014": "inteligencia.planes, inteligencia.versiones_plan", "HU-015": "inteligencia.recomendaciones_inversion, inteligencia.distribucion_inversion",
 "HU-016": "inteligencia.promociones, inteligencia.acciones", "HU-017": "inteligencia.exportaciones_megaprompt, inteligencia.exportacion_secciones",
 "HU-018": "inteligencia.exportaciones_megaprompt", "HU-019": "negocio.ventas, negocio.metas_plan, negocio.metas_semana",
 "HU-020": "marketplace.categorias, marketplace.aliados, marketplace.servicios, marketplace.solicitudes", "HU-021": "marketplace.solicitudes, marketplace.respuestas, marketplace.trabajos, marketplace.comisiones, marketplace.reglas_negocio",
 "HU-022": "marketplace.anuncios, marketplace.reglas_negocio", "HU-023": "marketplace.anuncios, marketplace.anuncio_interacciones",
 "HU-024": "marketplace.anuncios, identidad.usuarios", "HU-025": "telemetria.eventos, telemetria.requests_log",
 "HU-026": "— (frontend + formato RFC 9457)", "HU-027": "identidad.usuarios, negocio.negocios, negocio.finanzas",
}
EVENTOS_HU = {}
for t, s, p, cs, hu, _ in contratos.EV:
    for h in HU:
        n = int(h["id"][3:])
        for parte in hu.replace(" ", "").split(","):
            parte = parte.split("(")[0]
            if ".." in parte:
                a, b = parte.replace("HU-", "").split("..")
                if int(a) <= n <= int(b): EVENTOS_HU.setdefault(h["id"], []).append(t)
            elif parte == h["id"]:
                EVENTOS_HU.setdefault(h["id"], []).append(t)

def endpoints(hu_id):
    return [f"`{m.upper()} {r}`" for m, r, srv, roles, hu, *_ in contratos.E if hu_id in hu.replace(" ", "").split(",")]

def servicio(hu_id):
    s = sorted({srv for m, r, srv, roles, hu, *_ in contratos.E if hu_id in hu.replace(" ", "").split(",")})
    return ", ".join("svc-" + x for x in s) or "web"

def trazabilidad():
    filas = []
    for h in HU:
        eps = endpoints(h["id"])
        ev = sorted(set(EVENTOS_HU.get(h["id"], [])))
        modulo = f"{servicio(h['id'])}: " + (", ".join(eps) if eps else "componentes de UI")
        if ev: modulo += " · eventos: " + ", ".join(ev)
        filas.append(f"| {h['ep']} | {h['id']} | {', '.join(h['pantallas'])} | {TABLAS[h['id']]} | {modulo} | "
                     f"QA-{h['id'][3:]}-1, QA-{h['id'][3:]}-2, QA-{h['id'][3:]}-3 | {', '.join(h['metricas']) or '—'} |")
    return "\n".join(filas)

# ---------------------------------------------------------------- 06 Arquitectura
SERVICIOS = [
 ("api-gateway", "Única puerta de entrada: valida JWT, aplica rate limit, genera `X-Correlation-Id`, enruta y mide latencia", "—", "`/api/v1/*`", "RequestCompletado", "—", "Giancarlo Aguirre"),
 ("svc-identidad", "Registro, login, sesiones, roles, bloqueo por intentos, cuentas", "identidad", "`/auth`, `/cuenta`, `/admin/usuarios`", "UsuarioRegistrado, SesionIniciada, LoginFallido, UsuarioEliminado, UsuarioEstadoCambiado", "—", "Giancarlo Aguirre"),
 ("svc-negocio", "Perfil, catálogo, finanzas, zona, onboarding, ventas y seguimiento", "negocio", "`/negocio/*`", "OnboardingPasoCompletado, OnboardingCompletado, NegocioActualizado, VentaRegistrada", "UsuarioRegistrado, UsuarioEliminado, PlanAprobado", "César Dionicio"),
 ("svc-inteligencia", "Escaneo de competencia, posicionamiento, 4P, plan, inversión, promociones y megaprompt. Único servicio que llama a la IA (Gemini API)", "inteligencia", "`/analisis/*`, `/planes/*`, `/megaprompts`", "AnalisisCompletado, AnalisisFallido, PlanGenerado, PlanAprobado, MegapromptExportado, LlamadaIARealizada", "OnboardingCompletado, NegocioActualizado, UsuarioEliminado", "Ernesto Salazar"),
 ("svc-marketplace", "Aliados, cotizaciones, trabajos, comisiones (RN-01) y anuncios (RN-02, RN-05)", "marketplace", "`/aliados`, `/solicitudes`, `/anuncios`, `/aliado/panel`, `/admin/anuncios`", "CotizacionSolicitada, TrabajoCerrado, AnuncioRevisado, AnuncioInteraccion", "UsuarioRegistrado, UsuarioEstadoCambiado, UsuarioEliminado, OnboardingCompletado", "Giancarlo Aguirre"),
 ("svc-telemetria", "Guarda todos los eventos y calcula las métricas del Bloque A", "telemetria", "`/admin/metricas`", "—", "Todos los streams", "Ernesto Salazar"),
 ("apps/web", "Interfaz Next.js: 26 pantallas, guía de estilo v1", "—", "—", "—", "—", "César Dionicio"),
]

def arquitectura():
    serv = "\n".join(f"| **{a}** | {b} | {c} | {d} | {e} | {f} | {g} |" for a, b, c, d, e, f, g in SERVICIOS)
    return f"""
# 06 · Arquitectura de Software

Proyecto **Rumbo** · Iteración 1B · Estado: **pendiente de VISTO BUENO**
Decisiones base: ADR-008 (monolito descartado), ADR-009 (servicios + REST + eventos), ADR-018 (Redis Streams).

## 1. Vista general
![Diagrama de componentes](arquitectura/componentes.png)

Fuente editable: `arquitectura/componentes.mmd` (Mermaid).

**Estilo:** arquitectura orientada a servicios con **API Gateway REST** y **comunicación asíncrona por eventos**.
- **Síncrono (REST):** consultas y comandos rápidos que el usuario espera ver al instante. Respuesta < 800 ms (RNF-01).
- **Asíncrono (eventos):** procesos largos (análisis con IA de hasta 60 s) y efectos secundarios (telemetría, metas, perfiles). El servicio responde `202 Accepted` y el frontend consulta el progreso.
- **Regla de oro:** un servicio **nunca** lee la base de datos de otro. Lo que necesita, lo recibe en un evento (*event-carried state transfer*) o lo pide por REST a través del contrato.

## 2. Servicios
| Servicio | Responsabilidad | Esquema BD | Rutas (gateway) | Publica | Consume | Responsable |
|---|---|---|---|---|---|---|
{serv}

## 3. Flujo crítico: del onboarding al plan
![Secuencia del análisis](arquitectura/secuencia_analisis.png)

Fuente editable: `arquitectura/secuencia_analisis.mmd`.

## 4. Capas internas de cada servicio (la misma plantilla para los 5)
| Capa | Carpeta | Responsabilidad | No puede |
|---|---|---|---|
| Presentación (API) | `app/api/` | Routers FastAPI, códigos HTTP, dependencias de auth y rol | Tener lógica de negocio ni SQL |
| Esquemas (DTO) | `app/schemas/` | Modelos Pydantic de entrada y salida = contrato OpenAPI | Conocer la BD |
| Servicios (dominio) | `app/services/` | Reglas de negocio (RN-01..07), validaciones de los Gherkin, orquestación | Importar FastAPI |
| Repositorios | `app/repositories/` | Acceso a datos con SQLAlchemy 2 (consultas parametrizadas) | Tener reglas de negocio |
| Modelos ORM | `app/models/` | Mapeo de tablas del esquema propio | Referenciar tablas de otro esquema |
| Eventos | `app/events/` | Publicadores y consumidores (Redis Streams) con validación de JSON Schema | Procesar sin idempotencia |
| Núcleo | `app/core/` | Configuración (`.env`), seguridad JWT, errores RFC 9457, logs estructurados | — |
| Adaptadores externos | `app/adapters/` | Solo en svc-inteligencia: `AIProvider` (`GeminiProvider` con la Gemini API, `FakeAIProvider` para pruebas) y `CompetitorSource` (dataset semilla) | Filtrarse a otras capas |

Principios SOLID aplicados: inversión de dependencias en los adaptadores (el dominio depende de `AIProvider`, no de Gemini), responsabilidad única por capa y servicios abiertos a extensión por nuevos `CompetitorSource` (otros rubros) sin modificar el dominio.

## 5. Estructura del repositorio (monorepo)
```
rumbo/
├── apps/
│   └── web/                         # Next.js 15 + TypeScript + Tailwind (tokens de la guía de estilo)
│       ├── src/app/                 # rutas por pantalla (01_landing → /, 09_dashboard → /inicio …)
│       ├── src/components/          # Sidebar, Topbar, KpiCard, ChipPatrocinado…
│       ├── src/lib/api/             # cliente generado desde contracts/openapi/gateway-v1.yaml
│       └── tests/                   # Vitest + Testing Library; e2e con Playwright
├── services/
│   ├── gateway/
│   ├── identidad/
│   │   ├── app/{{api,schemas,services,repositories,models,events,core}}/
│   │   ├── migrations/              # Alembic (versionado por servicio)
│   │   ├── seeds/                   # datos deterministas
│   │   ├── tests/{{unit,integration,contract}}/
│   │   ├── Dockerfile · pyproject.toml · .env.example
│   ├── negocio/                     # misma plantilla
│   ├── inteligencia/                # + app/adapters/{{ai,competitors}}/ y prompts/ versionados
│   ├── marketplace/
│   └── telemetria/
├── packages/
│   └── rumbo_common/                # Python: sobre de eventos, cliente Redis Streams, errores RFC 9457, logging, verificación JWT
├── contracts/
│   ├── openapi/gateway-v1.yaml      # contrato REST (fuente de verdad)
│   └── eventos/*.schema.json        # contratos de eventos + catalogo.md
├── infra/
│   ├── docker-compose.yml           # postgres + redis + 6 servicios + web, para desarrollo y demo local
│   └── render.yaml                  # blueprint de despliegue (Iteración 6)
├── docs/                            # documentos vivos 01–08
└── .github/workflows/ci.yml         # lint + tests + cobertura por servicio
```

## 6. Seguridad
| Tema | Decisión |
|---|---|
| Autenticación | svc-identidad emite un JWT **RS256** (24 h) en cookie `rumbo_session` httpOnly, Secure, SameSite=Lax. Contraseñas con Argon2id |
| Validación del token | El gateway lo valida con la clave pública. **Cada servicio lo vuelve a validar** (defensa en profundidad), así que un servicio expuesto por error no queda abierto |
| Autorización (RBAC) | Dependencia `require_role("emprendedor")` en cada endpoint + verificación de propiedad del recurso en el repositorio. Si el recurso no es del usuario, responde **404** (no revela que existe: anti-IDOR, HU-003) |
| Rate limit | Login: 5 intentos por 15 min por email (HU-002). Regeneración de plan: 5 por día (RN-04, se cuenta en BD). Global: 60 req/min por usuario en el gateway |
| CSRF | Cookie SameSite=Lax + cabecera `X-Requested-With` obligatoria en métodos que modifican datos |
| Secretos | Solo en `.env` de cada servicio (en `.gitignore`), con `.env.example` documentado. La API key de Gemini llega por la variable de entorno `GEMINI_API_KEY`, nunca en un archivo del repo ni en el frontend |
| Datos personales | Los eventos y el megaprompt no llevan email, teléfono ni contraseña (RNF-09, Ley 29733) |

## 7. Resiliencia
- **Timeouts:** 5 s entre gateway y servicios; 60 s por llamada a la Gemini API, con 2 reintentos ante 429 y 5xx.
- **Reintentos:** publicación de eventos 3 veces con espera exponencial; consumo hasta 5 intentos y luego `rumbo.dlq`.
- **Respaldo:** el radar usa el dataset semilla (ADR-014) y lo marca en `analisis.fuente`. Si la Gemini API falla, el análisis queda «fallido» con «Reintentar» y la falla cuenta en A-12.
- **Aislamiento:** si svc-inteligencia cae, el login, el catálogo y el marketplace siguen funcionando (RNF-21).
- **Cold start (Render/Neon):** el frontend muestra una pantalla de espera y reintenta (RNF-04).

## 8. Observabilidad
- **Correlation-Id:** lo genera el gateway, viaja en la cabecera `X-Correlation-Id` y en cada evento. Permite seguir un flujo de punta a punta.
- **Logs:** JSON estructurado (`structlog`) con `servicio`, `correlation_id`, `usuario_id` y `duracion_ms`. Nunca con datos personales.
- **Métricas:** svc-telemetria calcula A-01 a A-16 desde `telemetria.eventos` y `telemetria.requests_log` (panel admin, HU-025).

## 9. Convenciones
- **API:** versionado en la ruta (`/api/v1`), recursos en plural y en español, errores RFC 9457, fechas ISO 8601 en UTC y montos en soles con 2 decimales.
- **Eventos:** nombre en pasado (`PlanAprobado`), sobre común versionado (ver `contracts/eventos/catalogo.md`).
- **Git:** ramas `feature/HU-XXX-nombre-corto` desde `develop`; PR con revisión cruzada; Conventional Commits; `main` solo recibe merges del PO.

## 10. Despliegue
| Entorno | Cómo |
|---|---|
| Local / demo | `docker compose up` levanta Postgres, Redis, los 6 servicios y la web |
| Nube | Web en Vercel; gateway y servicios en Render (un *web service* cada uno); Neon con un esquema por servicio; Upstash Redis; Gemini API (AI Studio) |
"""

# ---------------------------------------------------------------- 07 Modelo de datos
def modelo():
    return """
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
"""

# ---------------------------------------------------------------- 08 Plan
def plan():
    return """
# 08 · Plan de Iteraciones y Estrategia de Pruebas

Proyecto **Rumbo** · Iteración 1B · Estado: **pendiente de VISTO BUENO**

## 1. Estrategia de pruebas (pirámide)
| Nivel | Qué prueba | Herramienta | Dónde corre |
|---|---|---|---|
| Unitarias | Reglas de dominio (RN-01..07, margen, validaciones de los Gherkin) sin BD ni red | `pytest` · Vitest (web) | CI en cada PR |
| Integración | Endpoint → servicio → repositorio → PostgreSQL real | `pytest` + `httpx` + Postgres en Docker | CI |
| Contrato REST | Que cada servicio cumpla `gateway-v1.yaml` (tipos, códigos, errores) | `schemathesis` sobre el OpenAPI | CI |
| Contrato de eventos | Que lo publicado y lo consumido valide contra `*.schema.json` | `jsonschema` en publicadores y consumidores | CI |
| IA | Prompts y parseo con respuestas grabadas (sin gastar créditos) | `FakeAIProvider` con fixtures JSON | CI |
| End-to-end | Recorridos críticos del usuario en el navegador | Playwright | Antes de cada QA del PO |
| Manual (QA del PO) | Los 3 escenarios Gherkin de cada HU | Checklist QA-XXX-1..3 | Al cierre de cada iteración |

**Meta de cobertura:** ≥ 75% en `app/services` de cada servicio (RNF-17, A-13). El CI falla si baja.

**Identificadores de casos QA:** `QA-<número HU>-<escenario>`. Por ejemplo, `QA-014-2` es el escenario 2 («Ajustar») de la HU-014.

## 2. Iteración 2 · Base, autenticación y telemetría (17 SP + tareas técnicas)
| ID | Tarea técnica habilitadora | Responsable |
|---|---|---|
| TT-01 | Monorepo, `docker compose` (Postgres + Redis + servicios + web), plantilla de servicio | Giancarlo Aguirre |
| TT-02 | `rumbo_common`: sobre de eventos, cliente Redis Streams, errores RFC 9457, logging, verificación JWT | Giancarlo Aguirre |
| TT-03 | api-gateway: enrutamiento, JWT, rate limit, correlation-id, `RequestCompletado` | Giancarlo Aguirre |
| TT-04 | CI (lint, tests, cobertura) y Conventional Commits | Ernesto Salazar |
| TT-05 | Web: tokens de la guía de estilo, layout con Sidebar/Topbar, cliente OpenAPI | César Dionicio |
| TT-06 | IA real con la Gemini API (API key en variable de entorno, revisada el 04/12/2026) + `FakeAIProvider` | Ernesto Salazar |
| TT-07 | Seeds deterministas (sección 4 de `07_MODELO_DATOS.md`) | Ernesto Salazar |

**HU:** HU-001, HU-002, HU-003, HU-004 (svc-identidad + pantallas 02 y 03) y HU-025 base (svc-telemetria consumiendo eventos y panel admin mínimo).
**Gate de QA:** `docker compose up` arranca todo; QA-001..004 y QA-025; registros visibles en `identidad.usuarios` y `telemetria.eventos`.

## 3. Desglose de la Iteración 3 (MVP core)
| Sub-iteración | HU | SP | Servicios | Pruebas clave | Gate de QA |
|---|---|---|---|---|---|
| **3A · Onboarding** | HU-005, 006, 007, 008 | 13 | svc-negocio, web (04–07) | Unit: margen, presupuesto ≤ capital, radio. Integración: retomar el onboarding. Contrato: `OnboardingCompletado` | QA-005..008 completos; evento visible en el stream |
| **3B · Diagnóstico** | HU-009, 010, 011, 012 | 23 | svc-inteligencia, web (08, 10–12) | IA con fixtures: escaneo, respaldo con dataset semilla, JSON inválido → reintento. Integración: filtro por amenaza. E2E: onboarding → radar | QA-009..012; prueba de caída de la fuente y de la IA (marcas #falla-fuente y #falla-ia) |
| **3C · Plan** | HU-013, 014, 015, 016 | 21 | svc-inteligencia, web (13–16) | Unit: RN-03 (tope 20%), RN-04 (5 por día), coherencia con el presupuesto. Integración: versionado de ajustes. Contrato: `PlanAprobado` | QA-013..016 (`qa_iteracion_3c.py`). La meta en svc-negocio (consumir `PlanAprobado`) llegó con la HU-019 en la Iteración 4A |

**División por persona en la Iteración 3:**
- **Giancarlo Aguirre:** HU-009 (escaneo y eventos), soporte de la integración de eventos y revisión de seguridad de cada sub-iteración.
- **César Dionicio:** pantallas 04 a 16 y HU-010.
- **Ernesto Salazar:** prompts versionados y adaptadores de IA para HU-011 a HU-016.

## 4. Iteraciones 4 a 6 (resumen)
| Iteración | Contenido | Gate |
|---|---|---|
| 4 (33 SP, divisible en 4A Exportación + seguimiento y 4B Marketplace) | HU-017 a HU-024; panel de métricas completo; kit del piloto (Bloque B) | Regresión de la 3; métricas calculadas sin errores con datos reales |
| 5 (5 SP + pulido) | HU-026, HU-027; fidelidad visual contra las 26 pantallas; auditoría OWASP; RNF-01..21; piloto SUS con 5 a 10 evaluadores | 100% de los Gherkin del MVP; informe académico |
| 6 | `.env.production.example`, `render.yaml`, migraciones en producción, checklist de salida | El PO despliega manualmente |
"""
