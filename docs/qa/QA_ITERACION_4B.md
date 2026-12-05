# QA · Iteración 4B · Marketplace y moderación (HU-020 a HU-024)

Rama: `iteracion-4b` (sale de `ajuste-gemini`). Pantallas: 17, 18, 20, 21 y 22. Decisión nueva: ADR-023.

## Automático (`scripts/qa_iteracion_4b.py`, lo corre `INICIAR_RUMBO.bat`)
| ID | Qué se verifica |
|---|---|
| MKT-evento | `marketplace-worker` crea el perfil del aliado nuevo desde `UsuarioRegistrado` |
| QA-020-b | Búsqueda por texto y por categoría (aliados de demostración) |
| QA-020-2 | «¿Qué necesitas?» vacío → 422 «Describe lo que necesitas» y no se envía |
| QA-020-1 | La solicitud queda «Pendiente» y el aliado la recibe con el nombre del negocio |
| QA-021-2 | El aliado responde con precio y fecha; el emprendedor ve la respuesta |
| QA-021-3 | Otro aliado abre o responde una solicitud ajena → 404 |
| QA-021-1 | Aceptada y cerrada por S/ 150 → comisión 10% = S/ 15; el panel lo suma al mes. Cerrar sin aceptar → 409 |
| QA-022-3 | S/ 30 por 2 semanas → 422 «El mínimo es S/ 40 para 2 semanas» |
| QA-022-1 | 7 días y S/ 50 → «En revisión» |
| QA-022-b | Guardar borrador y enviarlo a revisión |
| QA-024-3 | Un emprendedor llama a la aprobación → 403 |
| QA-024-2 | Rechazo sin motivo → 422; con motivo → «Rechazado» |
| QA-024-1 | Aprobado → «Activo» por N semanas; el aliado ve los avisos en su panel |
| QA-023-1 | Patrocinados de la zona del negocio, máximo 2, todos con «Patrocinado» |
| QA-023-2 | Impresión y clic registrados (CTR) |
| QA-023-3 | Sin anuncios no hay espacio vacío (prueba unitaria + revisión visual) |
| QA-024-u | El admin lista aliados sin correo y desactiva uno; un emprendedor recibe 403 |
| QA-020-3 | Aliado desactivado → 409 «Este aliado no está disponible», no sale en la búsqueda y no puede iniciar sesión |
| A-06/07/08 | A-06, A-07 y A-08 con datos; embudo «Aliado contratado» |

## Revisión visual del PO (cuentas semilla, contraseña de `SEED_PASSWORD`)
- [ ] **17 · Aliados** (emprendedor con onboarding): filtros, búsqueda, tarjeta «Patrocinado» de Empaques Kraft Lima y aviso de datos de demostración.
- [ ] **18 · Solicitar cotización**: el envío vacío muestra «Describe lo que necesitas». Luego la pestaña «Mis solicitudes» muestra el estado.
- [ ] **20 · Panel del aliado** (`aliado@rumbo.pe`): KPI, solicitudes con «Responder» y «Marcar cerrado» (muestra la comisión antes de confirmar).
- [ ] **21 · Crear anuncio**: la vista previa cambia al escribir el título; con S/ 10 aparece el mínimo y no se crea.
- [ ] **22 · Panel admin** (`admin@rumbo.pe`): «Últimos usuarios» y «Anuncios por aprobar»; «Rechazar» pide motivo; Usuarios → Desactivar/Activar.
- [ ] **Inicio del emprendedor**: con un anuncio activo aparece la tarjeta «Patrocinado»; sin anuncios no queda hueco.

## Resultado
- Pruebas unitarias: svc-marketplace 27/27 (servicio nuevo), svc-identidad 22/22 (8 nuevas de HU-024), svc-telemetria 9/9 (A-07 y A-08). Web: 3 pruebas nuevas de reglas. Lint sin errores.
- Migración `0001_marketplace_inicial` probada arriba, abajo y arriba con el rol `marketplace_app`.
- QA de punta a punta (05/12/2026, PC del PO): **19/19**. Regresión: 15/15, 17/17, 17/17, 16/16 y 16/16.
- Eventos: el perfil del aliado nuevo se creó en 0.2 s y la desactivación llegó al marketplace en menos de 1 s.
- Métricas: A-07 = S/ 15 y A-08 = 100% (1 clic en 1 impresión de prueba). A-06 = 0%, porque el emprendedor del QA no aprobó su plan; la cotización cuenta solo si hay plan aprobado.
- Seed: 6 aliados de demostración cargados.
- Revisión visual del PO: **VISTO BUENO (05/12/2026)**. Iteración 4B aprobada, junto con ADR-023.
