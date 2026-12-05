# QA · Ajuste de seguridad de la nube (ADR-026)

Rama: `ajuste-seguridad` (sale de `develop`). Objetivo: compartir el link de Vercel sin arriesgar las cuotas gratuitas.

## Automático
| Dónde | Caso | Qué se verifica |
|---|---|---|
| Unitarias del gateway | borde, IP, límites | Sin secreto no se exige; con secreto solo pasa quien lo conoce; la IP sale de `x-rumbo-ip`; los límites solo cuentan lo creado |
| Unitarias de rumbo_common | borde en servicios | `/health` siempre abierto; el resto exige el secreto si está configurado |
| `INICIAR_RUMBO.bat` | regresión 2 a 5 | Todo sigue igual en local (sin secreto, límites altos) |
| `QA_NUBE.bat` | QA-SEG-1 | `/sistema/despertar` desde la web responde `listo` |
| `QA_NUBE.bat` | QA-SEG-2 | El gateway llamado directo responde 403 `GW-BORDE` |
| `QA_NUBE.bat` | QA-SEG-3 | Un servicio llamado directo responde 403 `SRV-BORDE` |

## Revisión del PO
- [ ] Abrir el login tras 15 min sin uso: aparece «Preparando Rumbo…» y luego todo carga sin esperas por pantalla.
- [ ] Registrar una cuenta nueva como emprendedor y completar el onboarding.

## Resultado
- Regresión local (PC del PO): 15/15, 17/17, 17/17, 16/16, 16/16, 19/19 y 10/10. CI del PR #5 en verde.
- `QA_NUBE` a través de Vercel: 15/15, 10/10 y QA-SEG 3/3 (despertar `listo`; gateway y servicio directos 403).
- Observación del PO: «Datos de demostración» aparecía también en Posicionamiento, 4P, Promociones y Plan, que escribe Gemini. Ahora solo el Radar la muestra; las demás dicen «Generado con IA».
- **VISTO BUENO (05/12/2026)**. ADR-026 aprobada.
