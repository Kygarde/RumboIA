# 04 · Estado del Proyecto

Actualizado: 05/12/2026

| Campo | Valor |
|---|---|
| Iteración actual | **6 · Despliegue** (aprobada; en producción en https://rumbo-ia-seven.vercel.app). Todo el backlog y la nube están en `develop` |
| Último VISTO BUENO | Iteración 6 · Despliegue en la nube (05/12/2026). Antes: 5 · Calidad y cierre, 4B · Marketplace y moderación, ajuste de proveedor de IA, 4A · Megaprompt y ventas, 3C · Plan, 3B · Análisis, 3A · Onboarding y 2 · Base, autenticación y telemetría |
| Módulos terminados | Diseño, backlog, arquitectura y contratos (0–1B). **Código (Iteración 2):** rumbo_common, api-gateway, svc-identidad, svc-telemetria (API + worker), web (pantallas 01, 02, 03, inicio con estado vacío, panel aliado base y panel admin), docker compose y CI. **Código (Iteración 3A):** svc-negocio (perfil, catálogo, finanzas, zona y cierre del onboarding con eventos), web (pantallas 04 a 07 e inicio con estado del onboarding). **Código (Iteración 3B):** svc-inteligencia (API + worker que consume `OnboardingCompletado`; escaneo con dataset semilla, amenaza, posicionamiento y diagnóstico 4P con `FakeAIProvider`), web (pantallas 08, 10, 11, 12, 25 e inicio con resumen). **Código (Iteración 3C):** svc-inteligencia genera el plan al terminar el análisis (objetivo, 3 estrategias, cronograma de 4 semanas), «¿Te parece este plan?» con aprobar, ajustar y regenerar (RN-04), inversión por reglas (RN-03) y promociones; web (pantallas 13 a 16 e inicio con acciones del plan). **Código (Iteración 4A):** svc-inteligencia arma el megaprompt de 8 secciones con plantilla e historial; svc-negocio suma un worker que consume `PlanAprobado` y el seguimiento de ventas contra la meta; web (pantallas 19 y 26). **Código (Iteración 4B):** svc-marketplace (API + worker): aliados, cotizaciones, comisiones, anuncios patrocinados y moderación; web (pantallas 17, 18, 20, 21 y 22). **Código (Iteración 5):** estados de error con código y pantalla 24 con avance; 404 amable; configuración de perfil y negocio con «Regenerar análisis y plan» y eliminación de cuenta (pantalla 23) |
| Pruebas | Iteración 2: 39 unitarias y QA de punta a punta 15/15 (A-09 = 234 ms, A-11 = 0%). Iteración 3A: 35 unitarias de svc-negocio y pruebas de reglas de la web; QA de punta a punta en la PC del PO: 17/17 casos de la 3A y 15/15 de regresión. Iteración 3B: 27 unitarias de svc-inteligencia y 1 nueva de telemetría (A-10, A-12); QA de punta a punta en la PC del PO: 17/17 de la 3B y regresión 15/15 y 17/17 (A-10 = 1,5 s). Iteración 3C: 38 unitarias nuevas de svc-inteligencia (65 en total), 1 de telemetría (A-04), 5 aserciones nuevas del gateway (POST /planes como ruta de IA) y 7 de la web; migración 0002 probada subir → bajar → subir con el rol del servicio. QA de punta a punta en la PC del PO: 16/16 de la 3C y regresión 15/15, 17/17 y 17/17 (plan listo 10,9 s después del onboarding). Iteración 4A: 15 unitarias nuevas de svc-inteligencia (80 en total), 16 de svc-negocio (51), 1 de telemetría (A-16) y 5 de la web; migración `0002_seguimiento` de negocio probada subir → bajar → subir con su rol. QA de punta a punta en la PC del PO: 16/16 de la 4A y regresión 15/15, 17/17, 17/17 y 16/16. Iteración 4B: 27 unitarias de svc-marketplace; QA 19/19. Iteración 5: 5 unitarias nuevas de svc-negocio (56), 1 de svc-inteligencia (95), 1 aserción del gateway y 8 de la web; QA de punta a punta en la PC del PO: 10/10 de la 5 y regresión 15/15, 17/17, 17/17, 16/16, 16/16 y 19/19 |
| Backlog | 27 HU · 112 SP (ver `02_BACKLOG_HU.md`) |
| Bugs abiertos | Ninguno. Corregidos: BUG-006 (en Render el gateway entregaba respuestas comprimidas en br o zstd como JSON; ya no reenvía `Accept-Encoding`) y BUG-007 (el consumidor cortaba cada espera de Redis con `TimeoutError`; conexión propia con tiempo de lectura mayor). BUG-005 (detectado por el primer CI en GitHub: una IP que no es válida en `X-Forwarded-For`, o el `testclient` de las pruebas, daba 500 en el login porque la columna es INET; ahora se guarda vacía). BUG-004 (el panel admin mostraba A-10 en % y no en segundos). BUG-003 (`iniciar.ps1` reutilizaba `$i` del bucle de espera para la respuesta de inteligencia). Corregidos en QA: BUG-001 migración sin permiso CREATE sobre la BD (503 en registro); BUG-002 script de QA sin UTF-8 en consola Windows; actualización de seguridad de Next.js 15.5.4 → 15.5.29 |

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
| Tareas técnicas | TT-01 a TT-05 y TT-07 hechas. **TT-06** (revisada el 04/12/2026): IA real con la Gemini API, guía en `docs/guias/GEMINI_API.md`; `FakeAIProvider` sigue en pruebas y QA |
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
| IA | `FakeAIProvider` (QA) o `GeminiProvider` (Gemini API, nivel gratuito) según `IA_PROVEEDOR`. El radar usa el dataset semilla (30 reposterías ficticias, «Datos de demostración»). Cambiar de proveedor no toca la capa de servicios |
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

## Ajuste · Proveedor de IA (aprobado el 05/12/2026)
| Indicador | Valor |
|---|---|
| Cambio | `svc-inteligencia` usa la Gemini API de AI Studio en nivel gratuito (`GeminiProvider`) en lugar de Vertex AI. `IA_PROVEEDOR` elige `fake` (QA) o `gemini` |
| Motivo | El PO no tiene créditos educativos; el crédito de US$300 no cubre la Gemini API de AI Studio y la prueba de Google Cloud pide un prepago de PEN 100 |
| Seguridad | La key vive en la variable de entorno de usuario `GEMINI_API_KEY`: nunca en el repo, en `.env` ni en el compose. `publicar.ps1` bloquea commits con una API key de Google |
| Privacidad | El nombre del negocio no viaja a la IA (RN-06); el piloto SUS usa negocios de demostración |
| Radar | Sigue con el dataset semilla (ADR-014). Foursquare Places queda como alternativa después de la 4B |
| Pruebas | 14 unitarias nuevas de svc-inteligencia (94 en total). Regresión con fake sin cambios. Prueba real 4/4: análisis en 12 s, plan en 6.7 s y llamadas de 2.4 a 4.9 s (A-10) |
| Decisiones | ADR-007, ADR-013 y ADR-014 revisadas (aprobadas con el VISTO BUENO del 05/12/2026) |

## Reporte de avance · Iteración 4B
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-020, HU-021, HU-022, HU-023, HU-024 (21 SP). Acumulado: 25 HU, 107 SP (96%). Velocidad: 17, 13, 23, 21, 12 y 21 SP. QA 19/19 |
| Servicio nuevo | **svc-marketplace** (puerto 8004) + `marketplace-worker`. Seed: 6 aliados de demostración (ficticios) y un anuncio activo para «Lima Norte» |
| Cotizaciones (HU-020, HU-021) | pendiente → respondida → aceptada → cerrada. Al cerrar se calcula la comisión con el % vigente (RN-01: 10%) y se copia al trabajo. Anti-IDOR: una solicitud ajena responde 404 |
| Anuncios (HU-022, HU-023) | Borrador o «En revisión»; mínimo S/ 20 por semana (RN-02, también `CHECK` en la BD). Máximo 2 por pantalla, de la zona del negocio, de aliados distintos y rotando por impresiones; siempre «Patrocinado» (RN-05). Impresión y clic se registran para el CTR |
| Moderación (HU-024) | El admin aprueba (activo por N semanas) o rechaza con motivo obligatorio; el aliado ve el resultado en su panel. El admin activa o desactiva usuarios: se cierran sus sesiones y el aliado desaparece del marketplace (`UsuarioEstadoCambiado`) |
| Métricas nuevas | A-07 (comisiones, S/, informativa), A-08 (CTR, meta ≥ 1%) y embudo «Aliado contratado». A-06 con datos |
| Cambios al modelo de datos | Marketplace: migración `0001_marketplace_inicial` (esquema v1 + `clientes` y `anuncios.revisado_at`). Identidad: sin migración. Contrato: 55 endpoints (+`GET /solicitudes/{id}`, `/aceptar`, `/anuncios/{id}/enviar`, `GET /admin/usuarios`) y 20 eventos (+`UsuarioEstadoCambiado`) |
| Decisiones | ADR-023 (aprobada con el VISTO BUENO del 05/12/2026) |
| Fuera de alcance | Edición del perfil del aliado y «Mis servicios»; pasarela de pago real del anuncio (la demo lo indica) |

## Reporte de avance · Iteración 5
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-026 (Must, 2 SP) y HU-027 (Should, 3 SP). Acumulado: 27 HU, 112 SP (100% del backlog). Velocidad: 17, 13, 23, 21, 12, 21 y 5 SP. QA 10/10 |
| Errores (HU-026) | Toda pantalla con datos muestra la pantalla 25: mensaje para la persona, «Reintentar», «Volver al inicio» y el código (`ANL-SIN`, `HTTP-503`, `RED-000`). Sin trazas internas. Límite de error global (`error.tsx`) y 404 amable. La pantalla 24 muestra el avance del onboarding («Llevas X de 4 pasos») |
| Configuración (HU-027) | Pantalla 23 con pestañas Perfil (nombre), Mi negocio (nombre, distrito y capital; solo emprendedor) y Privacidad. Al guardar se sugiere regenerar: `POST /negocio/reanalizar` vuelve a publicar `OnboardingCompletado` y el plan anterior se archiva. Editar después del onboarding publica `NegocioActualizado` |
| Eliminar cuenta | Confirmación escribiendo el correo («El correo no coincide» si no coincide). Ver ADR-024: baja lógica en identidad y negocio, borrado físico en inteligencia |
| Cambios al modelo de datos | Sin migraciones. Contrato: 56 endpoints (+`POST /negocio/reanalizar`). `UsuarioEliminado` ahora lo consumen negocio e inteligencia |
| Decisiones | ADR-024 (aprobada con el VISTO BUENO del 05/12/2026) |
| Fuera de alcance | Cambiar el correo o la contraseña; edición del perfil del aliado |

## Reporte de avance · Iteración 6
| Indicador | Valor |
|---|---|
| Alcance | Tarea técnica sin HU: poner Rumbo en la nube a costo S/ 0 (ADR-025) |
| Nube | Render Free: `rumbo-gateway`, `rumbo-identidad`, `rumbo-negocio`, `rumbo-inteligencia`, `rumbo-marketplace`, `rumbo-telemetria`. Neon Free (PostgreSQL), Upstash Free (Redis Streams), Vercel Hobby (web) |
| Cambios de código | Consumidores de eventos en un hilo de la API (`iniciar_en_hilo`, `CONSUMIDOR_EN_PROCESO`); puerto `$PORT` en los Dockerfile; el seed no crea cuentas con la contraseña de ejemplo en producción; `publicar.ps1` bloquea también claves de Render, URLs con clave de Upstash y Neon y llaves privadas |
| Herramientas | `render.yaml` y `scripts/nube.py` con `PREPARAR_NUBE.bat`, `CONFIGURAR_RENDER.bat`, `ESTADO_NUBE.bat`, `DESPERTAR_NUBE.bat` y `QA_NUBE.bat`. Guía: `docs/guias/DESPLIEGUE_NUBE.md` |
| Secretos | Solo en variables de entorno de usuario de Windows y en Render. Ninguno en el repo, en logs ni en el chat |
| Decisiones | ADR-025 (aprobada con el VISTO BUENO del 05/12/2026) |
| Resultado en la nube | QA a través de Vercel con Gemini real: 15/15 (Iteración 2) y 10/10 (Iteración 5). Regenerar análisis: 10,3 s. Eliminación de cuenta propagada en 8,1 s. Arranque en frío: hasta ~1 min por servicio; con `DESPERTAR_NUBE.bat` los 6 despiertan a la vez en menos de 40 s |

## Ajuste de seguridad · antes de compartir el link (ADR-026, aprobado el 05/12/2026)
| Indicador | Valor |
|---|---|
| Borde | `RUMBO_SECRETO_BORDE` en Vercel y en los 6 servicios de Render. Sin él: 403 `GW-BORDE` en el gateway y `SRV-BORDE` en los servicios |
| Límites | 10 cuentas por IP por hora (`GW-REGISTROS`), 3 análisis con IA por usuario por día (`GW-ANALISIS`), 60 solicitudes por minuto (`GW-429`). Solo cuentan lo que se creó. En local los dos primeros se suben a 1000 para el QA |
| Arranque en frío | El login y el registro llaman a `/sistema/despertar` y muestran «Preparando Rumbo…» si tarda |
| Herramientas | `COPIAR_SECRETO_VERCEL.bat`; `QA_NUBE.bat` agrega QA-SEG-1 a QA-SEG-3 |
| Resultado en la nube | QA a través de Vercel: 15/15 (Iteración 2), 10/10 (Iteración 5) y 3/3 (QA-SEG). Gateway y servicios directos: 403 |
| Etiquetas | «Datos de demostración» solo en el Radar, la única pantalla que muestra competidores con nombre. Posicionamiento, 4P, Promociones y Plan muestran «Generado con IA» (Gemini en la nube) |

## Radar con Google Maps (ADR-027, aprobado el 08/12/2026)
| Indicador | Valor |
|---|---|
| Código | `fuente_maps.py` (Vertex REST + token de cuenta de servicio con PyJWT, sin dependencias nuevas), `FuenteConRespaldo`, `RADAR_FUENTE`, `fuente_url` en el contrato de competidores, atribución en el Radar |
| Herramientas | `GUARDAR_LLAVE_GCP.bat`, `PROBAR_RADAR.bat`; `CONFIGURAR_RENDER.bat` carga la llave en `rumbo-inteligencia`. Guía: `docs/guias/GCP_VERTEX_AI.md` |
| Pruebas | 7 unitarias nuevas sin red (token, cuerpo con `googleMaps` y `latLng`, validación, atribución, respaldo) |
| Resultado | `PROBAR_RADAR`: modelo `gemini-3.8-flash` (`gemini-2.5-flash` da 404), 10 pastelerías reales en 1,5 km. `QA_NUBE`: 15/15, 10/10 y 3/3; regenerar análisis con Maps en 22,9 s. El PO comprobó en la web lugares reales, «Fuente: Google Maps» en todos y sin «Datos de demostración» |

## Próximo paso exacto
1. Presentación final: abrir el login 1 o 2 minutos antes para despertar los servicios.
2. Vigilar el crédito de GCP del proyecto `rumbo-radar` (dura 90 días o US$ 300); al terminarse, el radar vuelve solo a datos de demostración.
3. Pendiente técnico conocido: guardar solo `placeId` de Google Maps (términos de Grounding with Google Maps).
