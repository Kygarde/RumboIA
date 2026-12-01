# 04 · Estado del Proyecto

Actualizado: 01/12/2026

| Campo | Valor |
|---|---|
| Iteración actual | **3A · Onboarding** (por iniciar) |
| Último VISTO BUENO | Iteración 2 · Base, autenticación y telemetría (01/12/2026) |
| Módulos terminados | Diseño, backlog, arquitectura y contratos (0–1B). **Código (Iteración 2):** rumbo_common, api-gateway, svc-identidad, svc-telemetria (API + worker), web (pantallas 01, 02, 03, inicio con estado vacío, panel aliado base y panel admin), docker compose y CI |
| Pruebas | 39 unitarias, todas pasan (cobertura de la lógica entre 92% y 97%). QA de punta a punta en la PC del PO con Docker: 15 de 15 casos pasan (A-09 = 234 ms, A-11 = 0%) |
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

## Próximo paso exacto
1. El PO publica la Iteración 2 con `PUBLICAR_ITERACION_2.bat` (rama `iteracion-2`).
2. **Iteración 3A · Onboarding:** svc-negocio, pantallas 04 a 07 y HU-005 a HU-008.
