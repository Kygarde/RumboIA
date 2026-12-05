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
| **api-gateway** | Única puerta de entrada: valida JWT, aplica rate limit, genera `X-Correlation-Id`, enruta y mide latencia | — | `/api/v1/*` | RequestCompletado | — | Giancarlo Aguirre |
| **svc-identidad** | Registro, login, sesiones, roles, bloqueo por intentos, cuentas | identidad | `/auth`, `/cuenta`, `/admin/usuarios` | UsuarioRegistrado, SesionIniciada, LoginFallido, UsuarioEliminado, UsuarioEstadoCambiado | — | Giancarlo Aguirre |
| **svc-negocio** | Perfil, catálogo, finanzas, zona, onboarding, ventas y seguimiento | negocio | `/negocio/*` | OnboardingPasoCompletado, OnboardingCompletado, NegocioActualizado, VentaRegistrada | UsuarioRegistrado, UsuarioEliminado, PlanAprobado | César Dionicio |
| **svc-inteligencia** | Escaneo de competencia, posicionamiento, 4P, plan, inversión, promociones y megaprompt. Único servicio que llama a la IA (Gemini API) | inteligencia | `/analisis/*`, `/planes/*`, `/megaprompts` | AnalisisCompletado, AnalisisFallido, PlanGenerado, PlanAprobado, MegapromptExportado, LlamadaIARealizada | OnboardingCompletado, NegocioActualizado, UsuarioEliminado | Ernesto Salazar |
| **svc-marketplace** | Aliados, cotizaciones, trabajos, comisiones (RN-01) y anuncios (RN-02, RN-05) | marketplace | `/aliados`, `/solicitudes`, `/anuncios`, `/aliado/panel`, `/admin/anuncios` | CotizacionSolicitada, TrabajoCerrado, AnuncioRevisado, AnuncioInteraccion | UsuarioRegistrado, UsuarioEstadoCambiado, UsuarioEliminado, OnboardingCompletado | Giancarlo Aguirre |
| **svc-telemetria** | Guarda todos los eventos y calcula las métricas del Bloque A | telemetria | `/admin/metricas` | — | Todos los streams | Ernesto Salazar |
| **apps/web** | Interfaz Next.js: 26 pantallas, guía de estilo v1 | — | — | — | — | César Dionicio |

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
│   │   ├── app/{api,schemas,services,repositories,models,events,core}/
│   │   ├── migrations/              # Alembic (versionado por servicio)
│   │   ├── seeds/                   # datos deterministas
│   │   ├── tests/{unit,integration,contract}/
│   │   ├── Dockerfile · pyproject.toml · .env.example
│   ├── negocio/                     # misma plantilla
│   ├── inteligencia/                # + app/adapters/{ai,competitors}/ y prompts/ versionados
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
