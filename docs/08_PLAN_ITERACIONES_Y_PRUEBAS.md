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
