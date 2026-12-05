# Catálogo de eventos v1

Broker: **Redis Streams (Upstash)** — un stream por servicio productor, un *consumer group* por servicio consumidor.

## Sobre (envelope) común
| Campo | Tipo | Descripción |
|---|---|---|
| `event_id` | uuid | Identificador único. Los consumidores lo guardan en `eventos_procesados` para ser **idempotentes** |
| `type` | string | Nombre del evento en pasado (`PlanAprobado`) |
| `version` | int | Versión del contrato (1). Un cambio incompatible crea `version: 2` y convive con la anterior |
| `occurred_at` | date-time | Momento en que ocurrió, en UTC |
| `producer` | string | Servicio que lo publica |
| `correlation_id` | uuid | Viene del request original: permite seguir un flujo completo en los logs |
| `user_id` | uuid \| null | Usuario que originó la acción |
| `data` | object | Contenido específico (ver cada `.schema.json`) |

## Eventos
| Evento | Stream | Publica | Consumen | HU |
|---|---|---|---|---|
| `UsuarioRegistrado` | `rumbo.identidad` | svc-identidad | svc-negocio, svc-marketplace, svc-telemetria | HU-001 |
| `SesionIniciada` | `rumbo.identidad` | svc-identidad | svc-telemetria | HU-002 |
| `LoginFallido` | `rumbo.identidad` | svc-identidad | svc-telemetria | HU-002 |
| `UsuarioEliminado` | `rumbo.identidad` | svc-identidad | svc-negocio, svc-inteligencia, svc-marketplace, svc-telemetria | HU-027 |
| `UsuarioEstadoCambiado` | `rumbo.identidad` | svc-identidad | svc-marketplace, svc-telemetria | HU-024 |
| `OnboardingPasoCompletado` | `rumbo.negocio` | svc-negocio | svc-telemetria | HU-005..008 |
| `OnboardingCompletado` | `rumbo.negocio` | svc-negocio | svc-inteligencia, svc-marketplace, svc-telemetria | HU-008, HU-009, HU-020 |
| `NegocioActualizado` | `rumbo.negocio` | svc-negocio | svc-inteligencia, svc-telemetria | HU-027 |
| `VentaRegistrada` | `rumbo.negocio` | svc-negocio | svc-telemetria | HU-019 |
| `AnalisisCompletado` | `rumbo.inteligencia` | svc-inteligencia | svc-telemetria | HU-009..012 |
| `AnalisisFallido` | `rumbo.inteligencia` | svc-inteligencia | svc-telemetria | HU-009 |
| `PlanGenerado` | `rumbo.inteligencia` | svc-inteligencia | svc-telemetria | HU-013, HU-014 |
| `PlanAprobado` | `rumbo.inteligencia` | svc-inteligencia | svc-negocio, svc-telemetria | HU-014, HU-019 |
| `MegapromptExportado` | `rumbo.inteligencia` | svc-inteligencia | svc-telemetria | HU-017 |
| `LlamadaIARealizada` | `rumbo.inteligencia` | svc-inteligencia | svc-telemetria | HU-009..017 |
| `CotizacionSolicitada` | `rumbo.marketplace` | svc-marketplace | svc-telemetria | HU-020 |
| `TrabajoCerrado` | `rumbo.marketplace` | svc-marketplace | svc-telemetria | HU-021 |
| `AnuncioRevisado` | `rumbo.marketplace` | svc-marketplace | svc-telemetria | HU-022, HU-024 |
| `AnuncioInteraccion` | `rumbo.marketplace` | svc-marketplace | svc-telemetria | HU-023 |
| `RequestCompletado` | `rumbo.gateway` | svc-gateway | svc-telemetria | HU-025 (A-09, A-11) |

## Reglas de entrega
1. **Publicación:** después del `COMMIT` de la transacción local (`XADD`). Si falla la publicación, se reintenta 3 veces con espera exponencial y se registra el error.
2. **Consumo:** `XREADGROUP` con `BLOCK 30000` (30 s) para cuidar la cuota de comandos del plan gratuito. Se confirma con `XACK` solo después de procesar.
3. **Idempotencia:** antes de procesar, el consumidor inserta `event_id` en su tabla `eventos_procesados`; si ya existe, descarta el evento.
4. **Fallos:** tras 5 intentos fallidos, el evento pasa al stream `rumbo.dlq` (dead-letter) y se alerta en el panel admin.
5. **Privacidad:** ningún evento lleva email, teléfono ni contraseñas (RNF-09). `LoginFallido` no incluye el email.
6. **Retención:** cada stream se recorta con `MAXLEN ~ 10000` para no exceder los 256 MB del plan gratuito.
