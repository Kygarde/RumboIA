# 03 · Matriz de Métricas Dual y Matriz de Trazabilidad

Proyecto **Rumbo** · Iteración 1A · Actualizado: 05/12/2026 · Estado: **pendiente de VISTO BUENO**

> Todas las metas están **pendientes de validación por el PO**. Cada meta indica su sustento entre corchetes: **[S#]** es una fuente externa (sección 1.1) y **[H]** es una hipótesis del equipo, sin benchmark público confiable para este tipo de producto, que se recalibra con la línea base real de las Iteraciones 2 a 4.

## 1. Matriz de Métricas
| ID | Bloque | Categoría | Nombre del KPI | Definición y fórmula | Fuente / instrumentación | Meta objetivo (pendiente de validación) | HU relacionadas |
|---|---|---|---|---|---|---|---|
| A-01 | A-Código | Producto | Tasa de onboarding completo | Usuarios con los 4 pasos completos / usuarios registrados × 100 | Tabla de eventos: `user_registered`, `onboarding_completed` | ≥ 70% [H] | HU-001, HU-005 a HU-008, HU-025 |
| A-02 | A-Código | Producto | Tiempo hasta el primer plan (mediana) | Mediana de (`plan_generated.ts` − `user_registered.ts`) | Eventos con timestamp | ≤ 10 min [S6][H] | HU-005, HU-008, HU-009, HU-013 |
| A-03 | A-Código | Producto | Tasa de aprobación del plan | Planes aprobados / planes generados × 100 | Eventos `plan_generated`, `plan_approved` | ≥ 60% [H] | HU-014 |
| A-04 | A-Código | UX | Ajustes promedio por plan aprobado | Σ `plan_adjusted` / planes aprobados | Eventos | ≤ 2 [H] | HU-014 |
| A-05 | A-Código | Producto | Tasa de exportación de megaprompt | Planes exportados al menos 1 vez / planes aprobados × 100 | Eventos `megaprompt_exported` | ≥ 40% [H] | HU-017, HU-018 |
| A-06 | A-Código | Negocio | Conversión al marketplace | Emprendedores con ≥ 1 cotización / emprendedores con plan aprobado × 100 | Eventos `quote_requested` | ≥ 15% [H] | HU-020 |
| A-07 | A-Código | Negocio | Ingreso por comisiones (S/) | Σ (monto del trabajo cerrado × % de comisión) | Tabla de trabajos cerrados | Escenario base: S/ 225/mes con 100 emprendedores activos [RN-01][H] | HU-021 |
| A-08 | A-Código | Marketing | CTR de anuncios patrocinados | Clics / impresiones × 100 | Eventos `ad_impression`, `ad_click` | ≥ 1% [S5] | HU-022, HU-023 |
| A-09 | A-Código | Técnica | Latencia p95 de la API sin IA | Percentil 95 de la duración por request (excluye rutas de IA) | Middleware de logs | < 800 ms [S4] | HU-002, HU-025 |
| A-10 | A-Código | Técnica | Latencia p95 de generación con IA | Percentil 95 de la duración de las llamadas a la IA (Gemini API) | Log del servicio de IA | < 60 s con progreso visible [S4] | HU-009, HU-012, HU-013 |
| A-11 | A-Código | Técnica | Tasa de errores 5xx | Respuestas 5xx / total de respuestas × 100 | Middleware de logs | < 1% [S7] | HU-002, HU-003, HU-026 |
| A-12 | A-Código | Técnica | Tasa de fallo de la IA | Llamadas fallidas o con JSON inválido / llamadas totales × 100 | Log del servicio de IA | < 5% [H] | HU-009, HU-012 |
| A-13 | A-Código | Calidad / proceso | Cobertura de pruebas | Líneas cubiertas / líneas totales de la capa de servicios × 100 | Reporte de cobertura en CI | ≥ 75% [S3] | Todas |
| A-14 | A-Código | Proceso ágil | Velocidad del equipo | SP de HU aprobadas por iteración | `docs/04_ESTADO_PROYECTO.md` | Línea base en la Iteración 2 | Todas |
| A-15 | A-Código | Proceso ágil | HU aprobadas en QA al primer intento | HU aprobadas sin bug loop / HU entregadas × 100 | `docs/04_ESTADO_PROYECTO.md` | ≥ 70% [H] | Todas |
| A-16 | A-Código | Producto | Avance real contra meta del plan | Pedidos registrados / pedidos meta × 100 (por plan) | Tabla de ventas | Indicador informativo, sin meta global | HU-019 |
| B-01 | B-Piloto | UX | SUS (System Usability Scale) | Puntaje SUS estándar 0–100, promedio de evaluadores | Cuestionario SUS (sección 3) | ≥ 68; deseable ≥ 80 [S1] | Todas las de EP-02 a EP-05 |
| B-02 | B-Piloto | UX | Tasa de éxito por tarea | Tareas completadas sin ayuda / tareas intentadas × 100 | Plantilla de registro | ≥ 80% [H] | Según tarea |
| B-03 | B-Piloto | UX | Tiempo por tarea | Mediana de segundos por tarea | Cronómetro del facilitador | T1 ≤ 5 min [H]; resto: línea base | Según tarea |
| B-04 | B-Piloto | UX | Errores por tarea | Promedio de errores (clic equivocado, retroceso, ayuda pedida) | Plantilla de registro | ≤ 1 por tarea [H] | Según tarea |
| B-05 | B-Piloto | Producto | Utilidad percibida del plan | Promedio Likert 1–5 de «El plan me sirve para mi negocio» | Pregunta post-test | ≥ 4.0 de 5 [H] | HU-013, HU-015, HU-016 |
| B-06 | B-Piloto | Negocio / marketing | Intención de uso o de pago | % de evaluadores que responden 4 o 5 a «Usaría Rumbo cada mes» | Pregunta post-test | ≥ 60% [H] | Todas |

### 1.1 Sustento de las metas
| Ref. | Fuente | Dato | Cómo se aplica |
|---|---|---|---|
| S1 | Sauro y Lewis (MeasuringU); Bangor, Kortum y Miller (2008) | El SUS promedio de unos 500 estudios es **68** (DE 12.5); 68 es el percentil 50, no un «aprobado» | Meta mínima 68 (igualar el promedio de la industria); deseable 80 |
| S2 | Nielsen (NN/g), «Why you only need to test with 5 users»; Faulkner (2003) | 5 usuarios encuentran cerca del **85%** de los problemas; con 10 usuarios, el peor grupo encontró el 80% | Piloto de 5 a 10 evaluadores |
| S3 | Google Testing Blog, «Code Coverage Best Practices» (2020) | **60%** aceptable, **75%** encomiable, **90%** ejemplar | Meta 75% en la capa de servicios |
| S4 | Nielsen, «Response Times: The 3 Important Limits» | **1 s** mantiene el flujo de pensamiento; **10 s** es el límite de atención; más allá se necesita indicador de progreso | API < 800 ms (bajo 1 s). La IA puede tardar hasta 60 s, pero solo con progreso por etapas (pantalla 08) |
| S5 | WordStream, benchmarks de Google Ads | CTR promedio: **3.17%** en búsqueda y **0.46%** en display | Los anuncios de Rumbo son de display, pero segmentados por rubro y zona: meta 1%, el doble del display promedio |
| S6 | Nielsen (S4) + RNF-11 | Onboarding ≤ 5 min + análisis ≤ 1 min | Mediana ≤ 10 min hasta el primer plan |
| S7 | Práctica SRE común | < 1% de errores equivale a ≥ 99% de requests exitosos | Meta 5xx < 1% |

### Eventos de telemetría mínimos (Bloque A)
Los 19 eventos del catálogo `contracts/eventos/catalogo.md`. Por ejemplo: `UsuarioRegistrado`, `SesionIniciada`, `LoginFallido`, `OnboardingCompletado`, `AnalisisCompletado`, `PlanGenerado`, `PlanAprobado`, `MegapromptExportado`, `VentaRegistrada`, `CotizacionSolicitada`, `TrabajoCerrado`, `AnuncioInteraccion`, `LlamadaIARealizada` y `RequestCompletado` (latencia y status de cada request).

Cada evento guarda: `user_id`, `role`, `event`, `payload` (JSON, sin datos personales), `duration_ms` y `created_at`.

## 2. Protocolo de Validación Piloto (Bloque B)
- **Evaluadores:** 5 a 10 personas (sustento S2). Idealmente reposteros o microemprendedores reales; si no se consiguen, estudiantes que simulen el perfil.
- **Modalidad:** presencial o por videollamada. 30 min por persona. Un facilitador y un observador del equipo.
- **Entorno:** build de la Iteración 5 con datos semilla del negocio «Dulce Mía Repostería».
- **Consentimiento:** se informa que se registran tiempos y errores, sin grabar el rostro y de forma anónima.

### Tareas
| ID | Tarea | Éxito = | Métricas |
|---|---|---|---|
| T1 | Regístrate y completa el onboarding de tu negocio | Llega a la pantalla 08 | B-02, B-03, B-04 |
| T2 | Indica en qué gama de precio está tu negocio frente a tu zona | Responde según la pantalla 11 | B-02, B-03 |
| T3 | ¿Cuál es la P más débil de tu negocio? | Identifica la P de menor puntaje (pantalla 12) | B-02, B-03 |
| T4 | Pide un ajuste al plan para no usar delivery y apruébalo | El plan queda «Aprobado» sin delivery | B-02, B-03, B-04 |
| T5 | ¿Cuánto te recomienda invertir este mes? | Dice el monto de la pantalla 15 | B-02, B-03 |
| T6 | Exporta tu plan como megaprompt y cópialo | El texto queda en el portapapeles | B-02, B-03, B-04 |
| T7 | Pide una cotización a un fotógrafo | La solicitud queda enviada | B-02, B-03 |

### Plantilla de registro (una fila por evaluador y tarea)
| Evaluador | Tarea | ¿Completó? (S/N) | ¿Con ayuda? (S/N) | Tiempo (s) | N.° de errores | Observaciones |
|---|---|---|---|---|---|---|
| E01 | T1 | | | | | |

### Cuestionario SUS (escala 1 = Muy en desacuerdo, 5 = Muy de acuerdo)
1. Creo que me gustaría usar este sistema con frecuencia.
2. Encontré el sistema innecesariamente complejo.
3. Pensé que el sistema era fácil de usar.
4. Creo que necesitaría ayuda de una persona técnica para poder usarlo.
5. Encontré que las funciones del sistema estaban bien integradas.
6. Pensé que había demasiada inconsistencia en el sistema.
7. Imagino que la mayoría de las personas aprendería a usarlo muy rápido.
8. Encontré el sistema muy engorroso de usar.
9. Me sentí muy seguro usando el sistema.
10. Necesité aprender muchas cosas antes de poder usar el sistema.

**Cálculo:** en los ítems impares se toma (respuesta − 1); en los pares, (5 − respuesta). Se suma todo y se multiplica por 2.5. El resultado va de 0 a 100.

**Preguntas post-test:** B-05 «El plan me sirve para mi negocio» (1–5). B-06 «Usaría Rumbo cada mes» (1–5). Abierta: «¿Qué cambiarías?».

## 3. Matriz de Trazabilidad v1 (Iteración 1B)

Endpoints tomados de `contracts/openapi/gateway-v1.yaml` y eventos de `contracts/eventos/catalogo.md`. Tablas según `07_MODELO_DATOS.md`.
| Épica | ID HU | Pantalla(s) | Tabla(s) BD | Endpoint(s) / Módulo | Casos de prueba QA | Métrica(s) |
|---|---|---|---|---|---|---|
| EP-01 | HU-001 | 02_registro | identidad.usuarios | svc-identidad: `POST /auth/registro` · eventos: UsuarioRegistrado | QA-001-1, QA-001-2, QA-001-3 | A-01, A-15 |
| EP-01 | HU-002 | 03_login | identidad.usuarios, identidad.sesiones, identidad.intentos_login | svc-identidad: `POST /auth/login`, `GET /auth/me` · eventos: LoginFallido, SesionIniciada | QA-002-1, QA-002-2, QA-002-3 | A-09, A-11 |
| EP-01 | HU-003 | 09_dashboard_emprendedor, 20_panel_aliado, 22_panel_admin | identidad.sesiones (+ verificación de propiedad en cada servicio) | svc-identidad: `GET /auth/me` | QA-003-1, QA-003-2, QA-003-3 | A-11 |
| EP-01 | HU-004 | 09_dashboard_emprendedor, 03_login | identidad.sesiones | svc-identidad: `POST /auth/logout` | QA-004-1, QA-004-2, QA-004-3 | — |
| EP-02 | HU-005 | 04_onboarding_perfil_negocio, 24_estado_vacio_sin_plan | negocio.negocios, negocio.negocio_canales, negocio.canales_venta | svc-negocio: `GET /negocio`, `PUT /negocio` · eventos: OnboardingPasoCompletado | QA-005-1, QA-005-2, QA-005-3 | A-01, A-02 |
| EP-02 | HU-006 | 05_onboarding_catalogo | negocio.productos | svc-negocio: `GET /negocio/productos`, `POST /negocio/productos`, `PUT /negocio/productos/{id}`, `DELETE /negocio/productos/{id}` · eventos: OnboardingPasoCompletado | QA-006-1, QA-006-2, QA-006-3 | A-01 |
| EP-02 | HU-007 | 06_onboarding_capital_metas | negocio.finanzas | svc-negocio: `PUT /negocio/finanzas` · eventos: OnboardingPasoCompletado | QA-007-1, QA-007-2, QA-007-3 | A-01 |
| EP-02 | HU-008 | 07_onboarding_competencia_zona | negocio.zonas | svc-negocio: `PUT /negocio/zona`, `POST /negocio/onboarding/completar` · eventos: OnboardingCompletado, OnboardingPasoCompletado | QA-008-1, QA-008-2, QA-008-3 | A-01, A-02 |
| EP-03 | HU-009 | 08_analisis_en_progreso, 25_estado_error | inteligencia.analisis, inteligencia.competidores, inteligencia.llamadas_ia | svc-inteligencia, svc-negocio: `POST /negocio/onboarding/completar`, `GET /analisis/actual`, `GET /analisis/{id}`, `POST /analisis/{id}/reintentar`, `POST /analisis/{id}/ampliar` · eventos: AnalisisCompletado, AnalisisFallido, LlamadaIARealizada, OnboardingCompletado | QA-009-1, QA-009-2, QA-009-3 | A-02, A-10, A-12 |
| EP-03 | HU-010 | 10_radar_competencia, 24_estado_vacio_sin_plan | inteligencia.competidores | svc-inteligencia: `GET /analisis/actual`, `GET /analisis/{id}/competidores` · eventos: AnalisisCompletado, LlamadaIARealizada | QA-010-1, QA-010-2, QA-010-3 | — |
| EP-03 | HU-011 | 11_mapa_posicionamiento | inteligencia.posicionamientos | svc-inteligencia: `GET /analisis/{id}/posicionamiento` · eventos: AnalisisCompletado, LlamadaIARealizada | QA-011-1, QA-011-2, QA-011-3 | — |
| EP-03 | HU-012 | 12_analisis_4p, 25_estado_error | inteligencia.diagnosticos_4p, inteligencia.hallazgos | svc-inteligencia: `GET /analisis/{id}/diagnostico-4p` · eventos: AnalisisCompletado, LlamadaIARealizada | QA-012-1, QA-012-2, QA-012-3 | A-10, A-12 |
| EP-04 | HU-013 | 13_plan_estrategico | inteligencia.planes, inteligencia.versiones_plan, inteligencia.estrategias, inteligencia.acciones | svc-inteligencia: `GET /planes/actual`, `POST /planes` · eventos: LlamadaIARealizada, PlanGenerado | QA-013-1, QA-013-2, QA-013-3 | A-02, A-10 |
| EP-04 | HU-014 | 13_plan_estrategico, 14_ajuste_plan | inteligencia.planes, inteligencia.versiones_plan | svc-inteligencia: `POST /planes/{id}/aprobar`, `POST /planes/{id}/ajustar`, `POST /planes/{id}/regenerar` · eventos: LlamadaIARealizada, PlanAprobado, PlanGenerado | QA-014-1, QA-014-2, QA-014-3 | A-03, A-04 |
| EP-04 | HU-015 | 15_recomendacion_inversion | inteligencia.recomendaciones_inversion, inteligencia.distribucion_inversion | svc-inteligencia: `GET /planes/{id}/inversion` · eventos: LlamadaIARealizada | QA-015-1, QA-015-2, QA-015-3 | — |
| EP-04 | HU-016 | 16_promociones_sugeridas | inteligencia.promociones, inteligencia.acciones | svc-inteligencia: `GET /analisis/{id}/promociones`, `POST /planes/{id}/acciones` · eventos: LlamadaIARealizada | QA-016-1, QA-016-2, QA-016-3 | — |
| EP-05 | HU-017 | 13_plan_estrategico, 26_exportar_plan_megaprompt | inteligencia.exportaciones_megaprompt, inteligencia.exportacion_secciones | svc-inteligencia: `POST /planes/{id}/megaprompt` · eventos: LlamadaIARealizada, MegapromptExportado | QA-017-1, QA-017-2, QA-017-3 | A-05 |
| EP-05 | HU-018 | 26_exportar_plan_megaprompt | inteligencia.exportaciones_megaprompt | svc-inteligencia: `GET /megaprompts` | QA-018-1, QA-018-2, QA-018-3 | A-05 |
| EP-06 | HU-019 | 19_seguimiento_metricas | negocio.ventas, negocio.metas_plan, negocio.metas_semana | svc-negocio: `POST /negocio/ventas`, `GET /negocio/seguimiento` · eventos: PlanAprobado, VentaRegistrada | QA-019-1, QA-019-2, QA-019-3 | A-16 |
| EP-07 | HU-020 | 17_marketplace_aliados, 18_solicitud_cotizacion | marketplace.categorias, marketplace.aliados, marketplace.servicios, marketplace.solicitudes | svc-marketplace: `GET /aliados`, `GET /aliados/{id}`, `POST /solicitudes`, `GET /solicitudes` · eventos: CotizacionSolicitada, OnboardingCompletado | QA-020-1, QA-020-2, QA-020-3 | A-06 |
| EP-07 | HU-021 | 20_panel_aliado | marketplace.solicitudes, marketplace.respuestas, marketplace.trabajos, marketplace.comisiones, marketplace.reglas_negocio | svc-marketplace: `GET /solicitudes`, `GET /solicitudes/{id}`, `POST /solicitudes/{id}/respuesta`, `POST /solicitudes/{id}/aceptar`, `POST /solicitudes/{id}/cerrar`, `GET /aliado/panel` · eventos: TrabajoCerrado | QA-021-1, QA-021-2, QA-021-3 | A-07 |
| EP-07 | HU-022 | 21_crear_anuncio | marketplace.anuncios, marketplace.reglas_negocio | svc-marketplace: `POST /anuncios`, `POST /anuncios/{id}/enviar`, `GET /anuncios/mios` · eventos: AnuncioRevisado | QA-022-1, QA-022-2, QA-022-3 | A-08 |
| EP-07 | HU-023 | 09_dashboard_emprendedor, 17_marketplace_aliados | marketplace.anuncios, marketplace.anuncio_interacciones | svc-marketplace: `GET /anuncios/patrocinados`, `POST /anuncios/{id}/interacciones` · eventos: AnuncioInteraccion | QA-023-1, QA-023-2, QA-023-3 | A-08 |
| EP-08 | HU-024 | 22_panel_admin | marketplace.anuncios, identidad.usuarios | svc-identidad, svc-marketplace: `GET /admin/anuncios`, `POST /admin/anuncios/{id}/aprobar`, `POST /admin/anuncios/{id}/rechazar`, `GET /admin/usuarios`, `PATCH /admin/usuarios/{id}` · eventos: AnuncioRevisado, UsuarioEstadoCambiado | QA-024-1, QA-024-2, QA-024-3 | — |
| EP-08 | HU-025 | 22_panel_admin | telemetria.eventos, telemetria.requests_log | svc-telemetria: `GET /admin/metricas`, `GET /admin/metricas.csv` · eventos: RequestCompletado | QA-025-1, QA-025-2, QA-025-3 | A-01, A-02, A-03, A-05, A-09, A-11 |
| EP-09 | HU-026 | 24_estado_vacio_sin_plan, 25_estado_error | — (frontend + formato RFC 9457) | web: componentes de UI | QA-026-1, QA-026-2, QA-026-3 | A-11 |
| EP-09 | HU-027 | 23_configuracion_cuenta | identidad.usuarios, negocio.negocios, negocio.finanzas | svc-identidad, svc-negocio: `PATCH /cuenta`, `DELETE /cuenta`, `PUT /negocio`, `PUT /negocio/finanzas`, `POST /negocio/reanalizar` · eventos: NegocioActualizado, UsuarioEliminado | QA-027-1, QA-027-2, QA-027-3 | — |
