# QA · Iteración 4A: Megaprompt y seguimiento de ventas

Rama: `iteracion-4a` · Responsable de QA: Giancarlo Aguirre (PO) · Fecha de entrega: 04/12/2026
Historias: HU-017, HU-018 y HU-019 · Pantallas: 26 (exportar megaprompt) y 19 (métricas)
Contenedor nuevo: `negocio-worker` (consume `PlanAprobado`). Migración nueva: `0002_seguimiento` en svc-negocio.

## 1. Cómo levantarlo
Doble clic en **`INICIAR_RUMBO.bat`**. Reconstruye los contenedores y corre cinco QA automáticos:
- Regresión: `logs\qa_iteracion_2.log`, `qa_iteracion_3a.log`, `qa_iteracion_3b.log` y `qa_iteracion_3c.log`.
- Iteración 4A: `logs\qa_iteracion_4a.log`.

No hace falta borrar la base de datos. La primera vez, `negocio-worker` lee todo el historial de `PlanAprobado`, así que los planes que ya aprobaste en la 3C también tendrán su seguimiento.

## 2. Cómo funciona
**Megaprompt (HU-017 y HU-018).**
1. Se arma con una plantilla y los datos guardados del análisis y del plan, sin llamar a la IA (ADR-022): no inventa cifras y no cuesta créditos.
2. Tiene 8 secciones: ROL, CONTEXTO DEL NEGOCIO, POSICIONAMIENTO, ANÁLISIS 4P, PLAN APROBADO, PRESUPUESTO, TAREA y RESTRICCIONES. Las 5 del medio se pueden desmarcar.
3. No lleva el nombre del titular, su correo, teléfono ni coordenadas: solo el distrito. Si alguien escribe un correo o un celular en el nombre del negocio o de un producto, se reemplaza por «[dato omitido]».
4. La vista previa se actualiza sola y no se guarda. «Generar megaprompt» lo guarda en el historial, publica `MegapromptExportado` (A-05) y habilita copiar y descargar.

**Seguimiento (HU-019).**
1. Al aprobar el plan, `PlanAprobado` lleva la meta, la inversión de cada semana y la estrategia principal. `negocio-worker` la guarda.
2. Cada venta registrada cuenta como un pedido del plan. La meta se reparte en partes iguales por semana (línea punteada).
3. Desde la semana 3, si vas por debajo del 70% de la meta, aparece una sugerencia de refuerzo con el botón «Ajustar mi plan».
4. «Inversión a la fecha» suma lo que el cronograma invierte hasta la semana actual.

## 3. Checklist visual por Historia de Usuario
Usa un emprendedor con el plan generado (o crea uno nuevo y espera el plan).

### HU-017 · Exportar megaprompt (pantallas 13 y 26)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-017-3 | Con el plan en «Borrador», mira el botón «Exportar megaprompt» de la pantalla 13. Abre también http://localhost:3000/exportar. | El botón está deshabilitado con el aviso «Aprueba tu plan para exportarlo». La página de exportar muestra el mismo aviso y un enlace a tu plan. |
| QA-017-1 | Aprueba el plan y pulsa «Exportar megaprompt». Deja «Genérico», las 5 secciones y «Crear calendario de publicaciones». Pulsa «Generar megaprompt». | Ves la vista previa oscura con las 8 secciones (títulos en naranja) y el número de palabras. Aparece «Listo: tu megaprompt quedó guardado…». «Copiar al portapapeles» y «Descargar .md» funcionan. |
| QA-017-1b | Cambia la IA o desmarca secciones. | La vista previa cambia al instante; copiar y descargar se deshabilitan hasta volver a generar. |
| QA-017-2 | Lee el texto. | No aparece tu nombre, tu correo, un teléfono ni la ubicación exacta: solo «Los Olivos, Lima». |

### HU-018 · Exportaciones anteriores (pantalla 26)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-018-3 | Con un emprendedor que nunca exportó, pulsa «Ver exportaciones anteriores». | «Aún no exportaste ningún plan». |
| QA-018-1 | Genera 3 megaprompts con IA y tarea distintas. Abre «Ver exportaciones anteriores». | La lista muestra fecha, IA y tarea de cada uno, el más reciente primero. |
| QA-018-2 | Pulsa «Copiar» en uno. | El botón cambia a «Copiado» y el texto pegado es el guardado. |

### HU-019 · Ventas contra meta (pantalla 19)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-019-0 | Con un plan en borrador, menú «Métricas». | «Aprueba tu plan para medir tus resultados» con enlace a tu plan. |
| QA-019-1 | Con el plan aprobado, registra una venta de S/ 65 con «Torta de chocolate». | Se actualizan Pedidos (1 / meta), Ventas (S/ 65), el punto de la semana 1 en el gráfico y la lista «Últimas ventas». |
| QA-019-3 | Intenta guardar S/ 0 o un monto negativo. | «Ingresa un monto mayor a 0» y no se guarda. |
| QA-019-2 | (Unitario, con reloj simulado) Semana 3 con 26 de 40 pedidos. | Banner verde «Vas al 65% de tu meta. Refuerza «…» esta semana.» con el botón «Ajustar mi plan», que abre el panel de ajuste del plan. |

### Seguridad, métricas y regresión
| Caso | Qué valida |
|---|---|
| QA-003-2d/e | Otro emprendedor no ve tu historial ni exporta tu plan (404), y no registra ventas sin un plan aprobado propio. |
| A-05 / A-16 | En `/admin`: tasa de exportación, avance real contra meta (informativo) y el paso «Megaprompt exportado» en el embudo. A-10 ahora se muestra en segundos y A-04 «por plan». |
| Regresión | Los QA de las Iteraciones 2, 3A, 3B y 3C se vuelven a correr completos. |

## 4. Notas de alcance
- El megaprompt ya no pasa por las rutas de IA del gateway (es una plantilla): su latencia cuenta en A-09.
- «Inversión a la fecha» es la inversión programada en el cronograma, no un gasto registrado. Registrar gastos reales no está en el backlog.
- La venta acepta una fecha entre el inicio del plan y hoy, para registrar ventas de días anteriores.
- Decisión nueva, aprobada con el VISTO BUENO: ADR-022 (megaprompt por plantilla, sin IA).

## 5. Resultado
- Pruebas unitarias en la sesión de desarrollo: svc-inteligencia 80/80 (15 nuevas), svc-negocio 51/51 (16 nuevas), telemetría 8/8, gateway 6/6, reglas web 5/5 nuevas. Lint del CI sin errores en rumbo_common, gateway, negocio, inteligencia y telemetría.
- Migración `0002_seguimiento` probada en PostgreSQL 16 con el rol `negocio_app`: subir → bajar → subir.
- No probado en la sesión: repositorios SQL, API y worker con FastAPI, SQLAlchemy y Redis reales. Los cubre el QA de punta a punta.
- QA automático en la PC del PO (04/12/2026): **16/16 casos de la 4A pasan**. La regresión también pasa: Iteración 2 con 15/15, 3A con 17/17, 3B con 17/17 y 3C con 16/16.
- Megaprompt de 8 secciones con 666 palabras, sin datos del titular. Historial con 3 exportaciones en orden y texto idéntico al generado.
- `negocio-worker` guardó la meta antes del primer sondeo: 21 pedidos e inversión de S/ 255. Dos ventas (S/ 65 y S/ 18,50): 2/21 pedidos, 9,5% de avance, semana 1 real 2 contra meta 5. Sin eventos en la cola muerta.
- A-05 = 25% (el QA aprueba varios planes y exporta en uno) y A-16 = 9,5%.
- Revisión visual del checklist: **VISTO BUENO del PO (04/12/2026)**. Iteración 4A aprobada, junto con ADR-022.
