# QA · Ajuste de proveedor de IA (Gemini API) · 04/12/2026

Rama: `ajuste-gemini` (sale de `iteracion-4a`). Decisiones: ADR-007, ADR-013 y ADR-014 revisadas. Guía: `docs/guias/GEMINI_API.md`.

## Qué cambia
- `svc-inteligencia` puede usar la IA real: `IA_PROVEEDOR=gemini` usa `GeminiProvider`. El valor por defecto sigue siendo `fake`.
- La API key se lee de la variable de entorno de usuario `GEMINI_API_KEY`. No está en ningún archivo.
- El radar sigue con el dataset semilla («Datos de demostración»).

## Pasos del PO
1. Doble clic en `INICIAR_RUMBO.bat`. Es el modo QA con IA fake: todo el QA debe seguir igual (2, 3A, 3B, 3C y 4A).
2. Doble clic en `INICIAR_RUMBO_GEMINI.bat`. Es el modo real.
3. Escribe «listo». Claude revisa `logs/iniciar.log`, `logs/iniciar_gemini.log` y `logs/prueba_gemini.log`.

## Casos de la prueba real (`scripts/prueba_gemini.py`)
| ID | Qué se verifica |
|---|---|
| PG-1 | El análisis termina «completado» con la IA real |
| PG-2 | La lectura del posicionamiento tiene texto de la IA |
| PG-3 | El diagnóstico 4P trae las 4 P con puntaje y hallazgos |
| PG-4 | El plan v1 trae 3 estrategias y al menos 4 acciones |

En `logs/prueba_gemini.log` también sale la tabla `llamadas_ia`: el modelo debe ser `gemini-…` y no `fake-gemini-flash`. Ahí se ven los tokens, la duración (A-10) y el error, si hubo.

## Checklist de seguridad
- [ ] `logs/iniciar_gemini.log` no muestra la key.
- [ ] `git status` no muestra archivos nuevos con la key. `publicar.ps1` lo bloquea igual.
- [ ] En la web, el análisis sigue mostrando «Datos de demostración».

## Resultado
- Pruebas unitarias: 94/94 en svc-inteligencia (14 nuevas: 10 de `GeminiProvider` y 4 de la elección del proveedor). Lint sin errores.
- Modo QA (fake), corrido el 05/12/2026: regresión 15/15, 17/17, 17/17, 16/16 y 16/16. Sin cambios respecto de la 4A.
- Prueba real (`gemini-3.5-flash-lite`): **4/4**. Análisis completado en 12.0 s y plan v1 en 6.7 s más, con 3 estrategias y 6 acciones.
- Llamadas reales: posicionamiento 4.6 s, diagnóstico 4.9 s, promociones 4.0 s y plan 2.4 s, todas exitosas. Unos 2,700 tokens de entrada y 1,200 de salida por emprendedor. A-10 queda muy por debajo del umbral.
- Seguridad: los logs no contienen la key. El escaneo sigue con `dataset-semilla-v1`.
- Revisión del PO: **VISTO BUENO (05/12/2026)**. ADR-007, ADR-013 y ADR-014 quedan aprobadas.
