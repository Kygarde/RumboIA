# 04 · Estado del Proyecto

Actualizado: 04/12/2026

| Campo | Valor |
|---|---|
| Iteración actual | **4A · Megaprompt y ventas** (aprobada; falta publicar la rama `iteracion-4a`). Siguiente: 4B · Marketplace |
| Último VISTO BUENO | Iteración 4A · Megaprompt y ventas (04/12/2026). Antes: 3C · Plan, 3B · Análisis, 3A · Onboarding y 2 · Base, autenticación y telemetría |
| Módulos terminados | Diseño, backlog, arquitectura y contratos (0–1B). **Código (Iteración 2):** rumbo_common, api-gateway, svc-identidad, svc-telemetria (API + worker), web (pantallas 01, 02, 03, inicio con estado vacío, panel aliado base y panel admin), docker compose y CI. **Código (Iteración 3A):** svc-negocio (perfil, catálogo, finanzas, zona y cierre del onboarding con eventos), web (pantallas 04 a 07 e inicio con estado del onboarding). **Código (Iteración 3B):** svc-inteligencia (API + worker que consume `OnboardingCompletado`; escaneo con dataset semilla, amenaza, posicionamiento y diagnóstico 4P con `FakeAIProvider`), web (pantallas 08, 10, 11, 12, 25 e inicio con resumen). **Código (Iteración 3C):** svc-inteligencia genera el plan al terminar el análisis (objetivo, 3 estrategias, cronograma de 4 semanas), «¿Te parece este plan?» con aprobar, ajustar y regenerar (RN-04), inversión por reglas (RN-03) y promociones; web (pantallas 13 a 16 e inicio con acciones del plan). **Código (Iteración 4A):** svc-inteligencia arma el megaprompt de 8 secciones con plantilla e historial; svc-negocio suma un worker que consume `PlanAprobado` y el seguimiento de ventas contra la meta; web (pantallas 19 y 26) |
| Pruebas | Iteración 2: 39 unitarias y QA de punta a punta 15/15 (A-09 = 234 ms, A-11 = 0%). Iteración 3A: 35 unitarias de svc-negocio y pruebas de reglas de la web; QA de punta a punta en la PC del PO: 17/17 casos de la 3A y 15/15 de regresión. Iteración 3B: 27 unitarias de svc-inteligencia y 1 nueva de telemetría (A-10, A-12); QA de punta a punta en la PC del PO: 17/17 de la 3B y regresión 15/15 y 17/17 (A-10 = 1,5 s). Iteración 3C: 38 unitarias nuevas de svc-inteligencia (65 en total), 1 de telemetría (A-04), 5 aserciones nuevas del gateway (POST /planes como ruta de IA) y 7 de la web; migración 0002 probada subir → bajar → subir con el rol del servicio. QA de punta a punta en la PC del PO: 16/16 de la 3C y regresión 15/15, 17/17 y 17/17 (plan listo 10,9 s después del onboarding). Iteración 4A: 15 unitarias nuevas de svc-inteligencia (80 en total), 16 de svc-negocio (51), 1 de telemetría (A-16) y 5 de la web; migración `0002_seguimiento` de negocio probada subir → bajar → subir con su rol. QA de punta a punta en la PC del PO: 16/16 de la 4A y regresión 15/15, 17/17, 17/17 y 16/16 |
| Backlog | 27 HU · 112 SP (ver `02_BACKLOG_HU.md`) |
| Bugs abiertos | Ninguno. Corregidos: BUG-004 (el panel admin mostraba A-10 en % y no en segundos). BUG-003 (`iniciar.ps1` reutilizaba `$i` del bucle de espera para la respuesta de inteligencia). Corregidos en QA: BUG-001 migración sin permiso CREATE sobre la BD (503 en registro); BUG-002 script de QA sin UTF-8 en consola Windows; actualización de seguridad de Next.js 15.5.4 → 15.5.29 |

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
| Cambios al modelo de datos | `analisis`: `usuario_id` (anti-IDOR), `etapa` e `intentos`. `posicionamientos`: `puntos` (jsonb). Contrato: `POST /analisis/{id}/ampliar` y campos `radio_km`, `fuente`, `centro_lat`, `centro_lng` |

## Reporte de avance · Iteración 3C
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-013, HU-014, HU-015, HU-016 (21 SP). Acumulado: 17 HU, 74 SP (66%). Velocidad: 17, 13, 23 y 21 SP |
| Flujo | Al terminar el análisis, el worker genera las promociones y la versión 1 del plan. Ajustar y regenerar responden 202 y la web hace polling. Aprobar publica `PlanAprobado` |
| Reglas | RN-03: inversión ≤ mínimo(presupuesto, 20% del capital), 15% reservado para promociones. RN-04: 5 cambios por plan y por día (hora de Lima). El ajuste «sin delivery» se verifica: si la IA lo ignora, se reintenta |
| Métricas nuevas | A-02 (tiempo al primer plan) y A-03 (aprobación) ya tienen datos; A-04 (ajustes por plan aprobado) se calcula desde esta iteración. Embudo «Plan generado» y «Plan aprobado» |
| Cambios al modelo de datos | Migración `0002_plan`: `planes.usuario_id`, `generando_desde`, `error_codigo`, un plan por análisis y `acciones.canal`. Contrato: `POST /planes` y campos nuevos en `Plan`, `Inversion` y `Promocion` (51 endpoints) |
| Decisiones | ADR-019, ADR-020 y ADR-021 (aprobadas con el VISTO BUENO del 04/12/2026) |
| Fuera de alcance | Exportar megaprompt (HU-017, Iteración 4): el botón se habilita al aprobar y avisa que llega en la 4. La meta en svc-negocio llega con la HU-019 |

## Reporte de avance · Iteración 4A
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-017, HU-018, HU-019 (12 SP). Acumulado: 20 HU, 86 SP (77%). Velocidad: 17, 13, 23, 21 y 12 SP |
| Megaprompt | 8 secciones con los datos guardados del análisis y del plan (ADR-022). Vista previa en vivo sin guardar; «Generar» guarda en el historial y publica `MegapromptExportado` (A-05). Solo para planes aprobados (409 «Aprueba tu plan para exportarlo») |
| Seguimiento | `negocio-worker` consume `PlanAprobado` (ahora con la inversión por semana y la estrategia principal). Cada venta es un pedido; la serie real contra meta y la sugerencia de refuerzo (desde la semana 3, < 70%) salen de reglas puras |
| Métricas nuevas | A-05 con datos, A-16 (mediana del avance por negocio, informativa) y embudo «Megaprompt exportado» |
| Cambios al modelo de datos | Negocio: migración `0002_seguimiento` (`metas_plan.estrategia_principal`, `aprobado_at`, tabla `metas_semana`, índice de ventas por plan). Contrato: `?vista_previa=true`, `Seguimiento` y `Megaprompt` ampliados, `PlanAprobado` con 2 campos opcionales |
| Decisiones | ADR-022 (aprobada con el VISTO BUENO del 04/12/2026) |

## Próximo paso exacto
1. El PO publica con `PUBLICAR_ITERACION_4A.bat` (rama `iteracion-4a`) y escribe «listo». Se revisa `logs/publicar.log`.
2. Cambio de proveedor de IA: `svc-inteligencia` pasa de Vertex AI a la API de Gemini (AI Studio, nivel gratuito). El radar sigue con el dataset semilla. Se propone antes de aplicar.
3. **Iteración 4B:** svc-marketplace (aliados, cotizaciones, comisión, anuncios y moderación; pantallas 17, 18, 20, 21 y 22).
