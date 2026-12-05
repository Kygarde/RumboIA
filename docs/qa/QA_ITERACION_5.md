# QA · Iteración 5 · Calidad y cierre (HU-026 y HU-027)

Rama: `iteracion-5` (sale de `iteracion-4b`). Pantallas: 23, 24 y 25 (también la usa el 404). Decisión nueva: ADR-024.

## Automático (`scripts/qa_iteracion_5.py`, lo corre `INICIAR_RUMBO.bat`)
| ID | Qué se verifica |
|---|---|
| QA-026-1 | Sin análisis → 404 `ANL-SIN` en formato RFC 9457 (la web muestra la pantalla 24) |
| QA-026-2 | Ruta inexistente en el gateway → 404 `GW-404`, sin trazas internas |
| QA-026-3 | Página inexistente en la web → 404 con «No encontramos esta página» y «Volver al inicio» |
| QA-027-b | «Regenerar» sin onboarding → 409 `ONB-INCOMPLETO` |
| QA-027-1a | Editar distrito y capital después del onboarding; el negocio sigue completo |
| QA-027-1b | «Regenerar análisis y plan» → 202 y un análisis nuevo distinto del anterior |
| QA-027-p | Cambiar el nombre; nombre vacío → 422 |
| QA-027-3 | Correo de confirmación distinto → 422 «El correo no coincide»; la cuenta sigue activa |
| QA-027-2a | Correo correcto (aunque sea en mayúsculas) → 204; sesión revocada y ya no puede entrar |
| QA-027-2b | `UsuarioEliminado`: negocio dado de baja, análisis, planes y megaprompts borrados; un token copiado recibe 404 y no recrea el negocio |

## Revisión visual del PO (cuentas semilla, contraseña de `SEED_PASSWORD`)
- [ ] **23 · Configuración › Perfil**: cambia tu nombre y mira que el avatar de arriba se actualiza. El correo no se puede editar.
- [ ] **23 · Configuración › Mi negocio** (`emprendedor@rumbo.pe`): cambia el capital, guarda y pulsa «Regenerar análisis y plan». Te lleva al análisis en curso.
- [ ] **23 · Configuración › Privacidad**: «Eliminar cuenta» con un correo distinto muestra «El correo no coincide». **No elimines una cuenta semilla**: crea una cuenta nueva para probar la eliminación.
- [ ] **24 · Estado vacío**: con una cuenta nueva a medio onboarding, Análisis muestra «Llevas X de 4 pasos» y «Continuar».
- [ ] **25 · Estado de error**: apaga `inteligencia` (`docker compose -f infra/docker-compose.yml stop inteligencia`), abre Radar: mensaje, «Reintentar», «Volver al inicio» y el código. Luego enciéndelo con `start`.
- [ ] **404**: abre `http://localhost:3000/no-existe`.

## Resultado
- Pruebas unitarias: svc-negocio 56/56 (5 nuevas), svc-inteligencia 95/95 (1 nueva), gateway 6/6 (1 aserción nueva). Web: 8 pruebas nuevas (configuración y códigos de error). Lint sin errores.
- QA de punta a punta (05/12/2026, PC del PO): **10/10**. Regresión: 15/15, 17/17, 17/17, 16/16, 16/16 y 19/19.
- Primera corrida 9/10: QA-026-1 fallaba por la prueba, no por Rumbo (buscaba `Content-Type` con mayúsculas y el gateway lo envía en minúsculas). Corregido en el script.
- Tiempos: análisis nuevo tras «Regenerar» en 8,1 s; baja del negocio inmediata; análisis, planes y megaprompts borrados en 8,1 s.
- Revisión visual del PO: **VISTO BUENO (05/12/2026)**. Iteración 5 aprobada, junto con ADR-024.
