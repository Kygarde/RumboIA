# QA · Iteración 6 · Despliegue en la nube (ADR-025)

Rama: `iteracion-6` (sale de `develop`). Tarea técnica, sin HU nuevas. Guía: `docs/guias/DESPLIEGUE_NUBE.md`.

## Automático
| Dónde | Qué se verifica |
|---|---|
| CI de GitHub (PR a `develop`) | Lint, unitarias e integración de los 6 servicios y build de la web con los cambios (hilo consumidor, `$PORT`, seed) |
| `INICIAR_RUMBO.bat` | Regresión local completa (2 a 5) con los contenedores `*-worker` de siempre |
| `PREPARAR_NUBE.bat` | Cada rol de Neon entra a su esquema; Upstash responde `PONG` |
| `ESTADO_NUBE.bat` | Los 6 servicios de Render en `live` |
| `QA_NUBE.bat` | QA de las iteraciones 2 y 5 contra la nube, a través de Vercel y con Gemini |

## Revisión del PO en la nube
- [ ] Abrir la URL de Vercel e iniciar sesión con `emprendedor@rumbo.pe` y la contraseña de `RUMBO_NUBE_SEED_PASSWORD`.
- [ ] Ver un análisis generado por Gemini y su plan.
- [ ] Como `aliado@rumbo.pe`: ver solicitudes. Como `admin@rumbo.pe`: ver métricas (la telemetría llega al despertar el servicio).
- [ ] Confirmar que `Rumbo2026!` **no** entra en la nube.

## Resultado
Pendiente de la puesta en la nube por el PO.
