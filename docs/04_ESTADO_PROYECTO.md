# 04 · Estado del Proyecto

Actualizado: 01/12/2026

| Campo | Valor |
|---|---|
| Iteración actual | **1B · Arquitectura y Modelado de Datos** (entregada, pendiente de VISTO BUENO) |
| Último VISTO BUENO | Iteración 1A · HU, RNF, métricas, valor y stack (01/12/2026) |
| Módulos terminados | Diseño UX/UI (26 pantallas) · Backlog y métricas (1A) · Arquitectura, esquema SQL probado (18/18), OpenAPI (49 operaciones) y 19 contratos de eventos (1B) |
| Backlog | 27 HU · 112 SP (ver `02_BACKLOG_HU.md`) |
| Bugs abiertos | Ninguno (aún no hay código) |

## Reconciliación UX/UI (delta v1.2)
- Todas las HU Must y Should tienen pantalla. **No hacen falta pantallas nuevas.**
- La HU-004 (cerrar sesión) usa el menú del avatar: es un componente, no una pantalla.
- La HU-018 (historial de exportaciones, Could) usa un panel dentro de la pantalla 26. Si se aprueba, se agrega en la Iteración 4 sin pantalla nueva.
- El 404 de la HU-026 reutiliza el diseño de la pantalla 25.

## Pendiente de aprobación del PO (Iteración 1B)
1. Arquitectura de servicios, capas y estructura del monorepo (`06_ARQUITECTURA.md`).
2. Modelo de datos, relaciones, índices y desnormalizaciones justificadas (`07_MODELO_DATOS.md`).
3. Contratos de API y de eventos (`contracts/`).
4. Matriz de Trazabilidad v1 (`03_METRICAS_Y_TRAZABILIDAD.md`).
5. Plan de pruebas por sub-iteración y desglose de la Iteración 3 (`08_PLAN_ITERACIONES_Y_PRUEBAS.md`).

## Próximo paso exacto
Tras el VISTO BUENO de la 1B: **Iteración 2**. Tareas TT-01 a TT-07 (monorepo, gateway, librería común, CI, layout web, GCP y seeds) y las HU-001 a HU-004 y HU-025, en la rama `iteracion-2`.
