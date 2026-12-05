# QA · Iteración 3C: Plan estratégico

Rama: `iteracion-3c` · Responsable de QA: Giancarlo Aguirre (PO) · Fecha de entrega: 04/12/2026
Historias: HU-013, HU-014, HU-015 y HU-016 · Pantallas: 13, 14, 15, 16 y 09 (acciones del plan)
Servicio: `svc-inteligencia` (sin servicios nuevos). Migración nueva: `0002_plan`.

## 1. Cómo levantarlo
Doble clic en **`INICIAR_RUMBO.bat`**. Reconstruye los contenedores y corre cuatro QA automáticos:
- Iteración 2 (regresión): `logs\qa_iteracion_2.log`.
- Iteración 3A (regresión): `logs\qa_iteracion_3a.log`.
- Iteración 3B (regresión): `logs\qa_iteracion_3b.log`.
- Iteración 3C: `logs\qa_iteracion_3c.log`.

No hace falta borrar la base de datos: la migración `0002_plan` corre sola al arrancar `inteligencia`.

| Qué | URL |
|---|---|
| Web | http://localhost:3000 |
| Swagger de svc-inteligencia | http://localhost:8003/docs |

## 2. Cómo funciona el plan
1. Al terminar el análisis, el mismo worker genera las **promociones** y la **versión 1 del plan** (unos 3 s más).
2. El plan tiene un objetivo de 30 días, 3 estrategias (prioriza las P con menor puntaje en el 4P) y de 6 a 12 acciones repartidas en 4 semanas.
3. **Inversión (RN-03):** el tope del mes es el menor entre tu presupuesto y el 20% de tu capital. Las acciones del plan usan hasta el 85% del tope; el 15% queda libre para promociones. Si la IA propone gastar más, el sistema baja los costos en la misma proporción.
4. **«¿Te parece este plan?»:** aprobar publica `PlanAprobado`. Ajustar y regenerar crean una versión nueva en segundo plano (202) y la pantalla se actualiza sola. La versión anterior se guarda.
5. **RN-04:** 5 cambios (ajustes + regeneraciones) por plan y por día, en hora de Lima.
6. **Cuentas creadas antes de esta iteración:** su análisis no tiene plan. La pantalla 13 espera unos segundos y luego muestra «Generar mi plan estratégico».

**Datos de demostración.** El plan y las promociones los escribe el `FakeAIProvider` con tus números reales y el mismo formato JSON que se le pedirá a Gemini. Al regenerar cambia la redacción.

**Marca de prueba nueva.** Si el nombre del negocio contiene `#sin-resenas`, el dataset semilla trae competidores sin reseñas (HU-016 esc. 3).

## 3. Checklist visual por Historia de Usuario
Crea un emprendedor nuevo, completa los 4 pasos (capital S/ 1 500, presupuesto S/ 300, radio de 2 km) y espera a que termine el análisis.

### HU-013 · Plan estratégico (pantalla 13)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-013-1 | Menú «Plan estratégico» (o «Ver mi plan estratégico» en el 4P). | Título «Plan estratégico · Diciembre», etiqueta «Borrador», «Generado hoy». Objetivo con borde terracota, 3 tarjetas de estrategia con su P y el cronograma de 4 semanas con barras por P. «Ver las N acciones por semana» abre el detalle con el costo de cada acción. |
| QA-013-2 | Revisa los costos del detalle y la línea «Inversión del plan». | Ninguna acción supera tu presupuesto (S/ 300). El total del plan es S/ 255 de S/ 300. |
| QA-013-3 | (Unitario) La IA tarda más de 60 s. | La pantalla dice «Está tardando más de lo normal. Seguimos trabajando en segundo plano.» y ofrece «Avisarme cuando esté listo». Al terminar, Inicio muestra «Tu plan estratégico está listo». |

### HU-014 · ¿Te parece este plan? (pantallas 13 y 14)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-014-1 | Pulsa «Sí, aprobar plan». | La etiqueta cambia a «Aprobado» y se habilita «Exportar megaprompt» (avisa que la exportación llega en la Iteración 4). |
| QA-014-2 | Pulsa «Ajustar», elige «Sin delivery» y escribe «Prefiero enfocarme en ferias, no en delivery». Pulsa «Aplicar cambios». | El panel se cierra, aparece «Aplicando tus cambios…» y en unos segundos el plan pasa a la versión 2 · ajustada: la estrategia de Plaza ahora es vender en ferias y no queda ninguna acción de delivery. El plan vuelve a «Borrador». |
| QA-014-3 | Pulsa «Regenerar» hasta agotar los cambios del día. | El contador baja («Te quedan N cambios hoy»). Al llegar a 0 ves «Llegaste al límite diario de regeneraciones» y «Ajustar» y «Regenerar» quedan deshabilitados. |

### HU-015 · Inversión (pantalla 15)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-015-1 | Menú «Inversión». | «Invierte S/ 255 este mes», «17% de tu capital disponible», la dona con el reparto por canal y «Retorno estimado» con el rango en soles y 4 barras por semana. |
| QA-015-2 | Otro emprendedor con capital S/ 500 y presupuesto S/ 300. | El monto sugerido no pasa de S/ 100 (20% del capital). La línea «Tope del mes» lo explica. |
| QA-015-3 | Mira el aviso inferior. | «Estimación referencial. Ajusta según tus resultados reales.» |

### HU-016 · Promociones (pantalla 16)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-016-1 | Menú «Promociones». | Al menos 3 tarjetas con ilustración, título, el porqué (con un dato de tu zona o de tu catálogo) y «Costo: S/ X». Las pestañas filtran por precio, temporada y clientes nuevos. |
| QA-016-2 | Pulsa «Agregar al plan» en una promoción. | Aparece «… se agregó a tu cronograma» y la tarjeta cambia a «En tu plan». En la pantalla 13 aparece la fila «Promoción» en el cronograma. Si ya no cabe en tu tope, ves «Supera tu presupuesto del mes: te quedan S/ X». |
| QA-016-3 | Emprendedor con negocio `Prueba #sin-resenas`. | Aviso «No encontramos reseñas públicas en tu zona…». Ninguna promoción menciona reseñas. |

### Seguridad, métricas y regresión
| Caso | Qué valida |
|---|---|
| QA-003-2c | Otro emprendedor no puede leer la inversión, aprobar, ajustar, regenerar, agregar acciones ni ver las promociones de otro: recibe 404. |
| A-02 / A-03 / A-04 | En `/admin` aparecen el tiempo al primer plan, la tasa de aprobación y los ajustes promedio por plan aprobado; el embudo suma «Plan generado» y «Plan aprobado». |
| Regresión | Los QA de las Iteraciones 2, 3A y 3B se vuelven a correr completos. |

## 4. Notas de alcance
- «Exportar megaprompt» (HU-017) llega en la Iteración 4. En la 3C el botón respeta la regla: deshabilitado en borrador y habilitado al aprobar.
- La meta del plan en svc-negocio (consumir `PlanAprobado`) llega con la HU-019 en la Iteración 4.
- Los factores de retorno (×2,3 a ×3,2 por sol invertido) son referenciales y se calibran con el piloto (ADR-020).
- Decisiones nuevas, aprobadas con el VISTO BUENO: ADR-019 (plan automático al terminar el análisis), ADR-020 (inversión por reglas y reserva de 15% para promociones) y ADR-021 (conteo de RN-04).

## 5. Resultado
- Pruebas unitarias en la sesión de desarrollo: svc-inteligencia 65/65 (38 nuevas), telemetría 7/7, gateway 6/6, reglas web 9/9. Lint del CI sin errores.
- Migración `0002_plan` probada en PostgreSQL 16 con el rol `inteligencia_app`: subir → bajar → subir.
- No probado en la sesión: el repositorio SQL y la API con FastAPI (no hay red para instalar dependencias). Los cubre el QA de punta a punta.
- QA automático en la PC del PO (04/12/2026): **16/16 casos de la 3C pasan**. La regresión también pasa: Iteración 2 con 15/15, 3A con 17/17 y 3B con 17/17.
- Plan de punta a punta: listo 10,9 s después del onboarding (A-02 = 0,2 min). Objetivo «Conseguir 21 pedidos en 30 días», estrategias de precio, plaza y promoción, 11 acciones. Inversión S/ 255 (17% del capital), retorno S/ 590–820. Con capital S/ 500: tope S/ 100, sugerido S/ 85.
- El ajuste «Prefiero ferias, no delivery» creó la versión 2 en 1,7 s, sin delivery y conservando la promoción agregada. RN-04: restantes 4, 3, 2, 1 y 0; el sexto cambio responde 429.
- A-03 = 14,3% y A-04 = 1,0: el QA crea 7 planes y aprueba solo 1, así que A-03 no refleja uso real.
- Revisión visual del checklist: **VISTO BUENO del PO (04/12/2026)**. Iteración 3C aprobada, junto con ADR-019, ADR-020 y ADR-021.
