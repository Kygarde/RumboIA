# 04 · Estado del Proyecto

Actualizado: 01/12/2026

| Campo | Valor |
|---|---|
| Iteración actual | **3C · Plan** (por iniciar) |
| Último VISTO BUENO | Iteración 3B · Análisis (01/12/2026). Antes: 3A · Onboarding y 2 · Base, autenticación y telemetría |
| Módulos terminados | Diseño, backlog, arquitectura y contratos (0–1B). **Código (Iteración 2):** rumbo_common, api-gateway, svc-identidad, svc-telemetria (API + worker), web (pantallas 01, 02, 03, inicio con estado vacío, panel aliado base y panel admin), docker compose y CI. **Código (Iteración 3A):** svc-negocio (perfil, catálogo, finanzas, zona y cierre del onboarding con eventos), web (pantallas 04 a 07 e inicio con estado del onboarding). **Código (Iteración 3B):** svc-inteligencia (API + worker que consume `OnboardingCompletado`; escaneo con dataset semilla, amenaza, posicionamiento y diagnóstico 4P con `FakeAIProvider`), web (pantallas 08, 10, 11, 12, 25 e inicio con resumen) |
| Pruebas | Iteración 2: 39 unitarias y QA de punta a punta 15/15 (A-09 = 234 ms, A-11 = 0%). Iteración 3A: 35 unitarias de svc-negocio y pruebas de reglas de la web; QA de punta a punta en la PC del PO: 17/17 casos de la 3A y 15/15 de regresión. Iteración 3B: 27 unitarias de svc-inteligencia y 1 nueva de telemetría (A-10, A-12); QA de punta a punta en la PC del PO: 17/17 de la 3B y regresión 15/15 y 17/17 (A-10 = 1,5 s) |
| Backlog | 27 HU · 112 SP (ver `02_BACKLOG_HU.md`) |
| Bugs abiertos | Ninguno. Corregidos en QA: BUG-001 migración sin permiso CREATE sobre la BD (503 en registro); BUG-002 script de QA sin UTF-8 en consola Windows; actualización de seguridad de Next.js 15.5.4 → 15.5.29 |

## Reconciliación UX/UI (delta v1.2)
- Todas las HU Must y Should tienen pantalla. **No hacen falta pantallas nuevas.**
- La HU-004 (cerrar sesión) usa el menú del avatar: es un componente, no una pantalla.
- La HU-018 (historial de exportaciones, Could) usa un panel dentro de la pantalla 26. Si se aprueba, se agrega en la Iteración 4 sin pantalla nueva.
- El 404 de la HU-026 reutiliza el diseño de la pantalla 25.

## Reporte de avance · Iteración 2
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-001, HU-002, HU-003, HU-004, HU-025 (17 SP) |
| HU pendientes del MVP | 22 (95 SP) |
| Tareas técnicas | TT-01 a TT-05 y TT-07 hechas. **TT-06:** guía de GCP lista (`docs/guias/GCP_VERTEX_AI.md`); el `FakeAIProvider` pasa a la 3B, cuando exista svc-inteligencia |
| Casos parciales | QA-001-1 (el onboarding llega en 3A) y QA-003-2 (IDOR con el primer recurso con dueño, en 3A) |
| Métricas medibles hoy | A-09, A-11 y embudo «Registro» (A-01 cuando exista el onboarding). A-13: cobertura de 92% a 97% en la lógica. A-14: velocidad de 17 SP |

## Reporte de avance · Iteración 3A
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-005, HU-006, HU-007, HU-008 (13 SP). Acumulado: 9 HU, 30 SP |
| Casos que se completan | QA-001-1 (registro → onboarding) y QA-003-2 (IDOR sobre productos: 404 igual que un id inexistente) |
| Eventos nuevos en el bus | `OnboardingPasoCompletado` (por paso) y `OnboardingCompletado` (con el resumen de los datos para svc-inteligencia) |
| Métricas medibles hoy | A-01 (onboarding completo) y embudo «Onboarding completo» |
| Fuera de alcance | Subir fotos (por ahora se pega un enlace; Iteración 5). El escaneo y el plan llegan en la 3B |

## Reporte de avance · Iteración 3B
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-009, HU-010, HU-011, HU-012 (23 SP). Acumulado: 13 HU, 53 SP |
| Servicio nuevo | svc-inteligencia: API (8003) + worker. Consume `OnboardingCompletado`; publica `AnalisisCompletado`, `AnalisisFallido` y `LlamadaIARealizada` |
| IA | `FakeAIProvider` y dataset semilla (30 reposterías ficticias, deterministas). Vertex AI + grounding con Maps se conecta cuando exista el proyecto de GCP (TT-06) sin cambiar la capa de servicios |
| Métricas nuevas | A-10 (latencia p95 de la IA) y A-12 (tasa de fallo de la IA) en el panel admin; embudo «Análisis completado» |
| Cambios al modelo de datos | `analisis`: `usuario_id` (anti-IDOR), `etapa` e `intentos`. `posicionamientos`: `puntos` (jsonb). Contrato: `POST /analisis/<built-in function id>/ampliar` y campos `radio_km`, `fuente`, `centro_lat`, `centro_lng` |

## Próximo paso exacto
1. El PO publica con `PUBLICAR_ITERACION_3B.bat` (rama `iteracion-3b`).
2. **Iteración 3C · Plan:** plan estratégico, ajuste, inversión y promociones (pantallas 13 a 16).
