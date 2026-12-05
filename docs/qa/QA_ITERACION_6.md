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
- [x] Abrir la URL de Vercel e iniciar sesión con `emprendedor@rumbo.pe` y la contraseña de `RUMBO_NUBE_SEED_PASSWORD`.
- [x] Ver un análisis generado por Gemini y su plan.
- [x] Como `aliado@rumbo.pe`: ver solicitudes. Como `admin@rumbo.pe`: ver métricas (la telemetría llega al despertar el servicio).
- [x] Confirmar que `Rumbo2026!` **no** entra en la nube.

## Resultado
- Neon y Upstash listos (`PREPARAR_NUBE`): 5 roles entran a su esquema; Upstash responde `PONG`.
- Render: los 6 servicios en `live`. Vercel: `https://rumbo-ia-seven.vercel.app`.
- Primer `QA_NUBE`: fallas en las escrituras. `DIAGNOSTICO_NUBE` mostró dos defectos que solo aparecen en Render:
  - **BUG-006:** el borde de Render pedía al servicio la respuesta comprimida (br/zstd) con el `Accept-Encoding` que reenviaba el gateway; httpx no la descomprimía y el gateway entregaba bytes comprimidos marcados como JSON. Corrección: el gateway ya no reenvía `Accept-Encoding` y httpx se instala con `brotli` y `zstd`.
  - **BUG-007:** el hilo consumidor cortaba cada espera de `XREADGROUP` (30 s) con `TimeoutError` de redis-py. Corrección: conexión propia del consumidor con tiempo de lectura mayor que el BLOCK, keepalive y health check (`redis_consumidor`).
- Correcciones publicadas (PR #3) y desplegadas. Segundo `QA_NUBE` a través de Vercel con Gemini real: **15/15** (Iteración 2) y **10/10** (Iteración 5).
- Revisión del PO en `https://rumbo-ia-seven.vercel.app`: arranque en frío de un par de minutos sin despertar los servicios antes; con `DESPERTAR_NUBE.bat` despiertan a la vez. **VISTO BUENO (05/12/2026)**. Iteración 6 aprobada, junto con ADR-025.
