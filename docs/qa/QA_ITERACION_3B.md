# QA · Iteración 3B: Análisis de competencia

Rama: `iteracion-3b` · Responsable de QA: Giancarlo Aguirre (PO) · Fecha de entrega: 01/12/2026
Historias: HU-009, HU-010, HU-011 y HU-012 · Pantallas: 08, 09 (resumen), 10, 11, 12, 24 y 25
Servicio nuevo: `svc-inteligencia`: API en el puerto 8003 y un worker que escucha el bus.

## 1. Cómo levantarlo
Doble clic en **`INICIAR_RUMBO.bat`**. Agrega dos contenedores, `inteligencia` e `inteligencia-worker`, y corre tres QA automáticos:
- Iteración 2 (regresión): `logs\qa_iteracion_2.log`.
- Iteración 3A (regresión): `logs\qa_iteracion_3a.log`.
- Iteración 3B: `logs\qa_iteracion_3b.log`.

No hace falta borrar la base de datos. El esquema `inteligencia` y su rol ya existen; la migración corre sola.

| Qué | URL |
|---|---|
| Web | http://localhost:3000 |
| Swagger de svc-inteligencia | http://localhost:8003/docs |

## 2. Cómo funciona el análisis
1. «Generar mi plan» (paso 4) publica `OnboardingCompletado` en el bus.
2. El worker de inteligencia lo recibe, crea el análisis y corre 4 etapas:
   1. busca competidores;
   2. analiza reseñas y precios;
   3. calcula el posicionamiento;
   4. arma el diagnóstico 4P.
3. Guarda el avance después de cada etapa. La pantalla 08 lo lee cada 1,2 s.
4. Cada llamada a la IA publica `LlamadaIARealizada`. Telemetría calcula con esos eventos A-10 (latencia p95) y A-12 (tasa de fallo).

**Datos de demostración.** Mientras no exista el proyecto de GCP (TT-06), se usan dos sustitutos:
- **Dataset semilla:** 30 reposterías **ficticias**, ubicadas siempre en el mismo lugar alrededor de tu pin. Un radio de 2 km trae 14 competidores, 1 km trae 3 y 0,5 km trae 0.
- **`FakeAIProvider`:** escribe la lectura y el diagnóstico con tus números reales y con el mismo formato JSON que se le pedirá a Gemini.

La web marca estos datos con la etiqueta «Datos de demostración». Cambiar a Vertex AI solo cambia el adaptador (`IA_PROVEEDOR=vertex`).

**Marcas de prueba.** Si el nombre del negocio contiene `#falla-fuente`, falla la búsqueda. Si contiene `#falla-ia`, la IA devuelve JSON inválido. En los dos casos solo falla el primer intento, así se puede probar «Reintentar». Solo funcionan con el proveedor fake.

## 3. Checklist visual por Historia de Usuario

### HU-009 · Escaneo con progreso (pantallas 08 y 25)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-009-1 | Crea un emprendedor nuevo y completa los 4 pasos con radio de 2 km. Pulsa «Generar mi plan». | Ves «Estamos armando tu plan»: la barra avanza y las etapas se marcan con check. La primera dice «Competencia encontrada: 14 negocios». Al terminar, vas a Inicio. |
| QA-009-2 | Otro emprendedor con radio de **0,5 km**. | Ves «No encontramos competidores en 0,5 km» con los botones «Ampliar a 1 km / 2 km / 3 km». Al pulsar 2 km, el análisis vuelve a correr y encuentra 14. |
| QA-009-3 | Otro emprendedor cuyo negocio se llame `Prueba #falla-fuente`. | Ves la pantalla 25: «No pudimos terminar tu análisis», «Reintentar» y el código ANL-504. Al pulsar «Reintentar», el análisis termina bien. |

### HU-010 · Radar (pantalla 10)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-010-1 | Menú «Radar». | Mapa con tu pin terracota, el círculo de 2 km y los pines en rojo, ámbar y verde. A la derecha, la lista con distancia, precio promedio y calificación. |
| QA-010-2 | Pulsa «Amenaza alta». | El mapa y la lista muestran solo los rojos. «Todos» los vuelve a mostrar. |
| QA-010-3 | Con un emprendedor que no terminó el onboarding, abre «Radar». | Estado vacío con «Empezar ahora». |

### HU-011 · Posicionamiento (pantalla 11)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-011-1 | Menú «Posicionamiento». | Matriz con los competidores en gris, tu punto «Tú» en terracota y el nombre de tu cuadrante. |
| QA-011-2 | Lee la tarjeta «Lectura de tu posición». | 2 o 3 frases que comparan tu precio promedio con el de la zona, en soles y en porcentaje. |
| QA-011-3 | (Unitario) Menos de 3 competidores con precio. | Aviso de «posicionamiento referencial» con el motivo. |

### HU-012 · Diagnóstico 4P (pantalla 12)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-012-1 | Menú «Análisis 4P». | 4 tarjetas (Producto, Precio, Plaza y Promoción), cada una con puntaje sobre 10 y al menos 1 hallazgo. |
| QA-012-2 | Lee el hallazgo de Precio. | Cita el dato comparado, por ejemplo «S/ 46 frente a S/ 43 de 13 competidores». |
| QA-012-3 | Negocio llamado `Prueba #falla-ia`. | La IA falla 2 veces y aparece la pantalla 25 con ANL-IA. Los fallos se ven en A-12 del panel admin. «Reintentar» lo resuelve. |

### Seguridad, métricas y regresión
| Caso | Qué valida |
|---|---|
| QA-003-2b | Otro emprendedor no puede leer el análisis, el radar, el posicionamiento ni el 4P de otro: recibe 404. |
| A-10 / A-12 | En `/admin` (admin@rumbo.pe) aparecen la latencia p95 de la IA y la tasa de fallo de la IA, y el embudo suma «Análisis completado». |
| Regresión | Los QA de las Iteraciones 2 y 3A se vuelven a correr completos. |

## 4. Notas de alcance
- «Ver mi plan estratégico» y «Acciones del plan» quedan deshabilitados hasta la 3C.
- La calidad percibida del emprendedor se estima con el promedio de la zona, porque aún no tiene reseñas propias. La pantalla lo explica.

## 5. Resultado
- QA automático en la PC del PO (01/12/2026): **17/17 casos de la 3B pasan**. La regresión también pasa: Iteración 2 con 15/15 y 3A con 17/17.
- Análisis de punta a punta: 14 competidores en 6,9 s (3 de amenaza alta, 8 media, 3 baja). Cuadrante Premium. Puntajes 4P: 8, 7, 7 y 7.
- A-10 = 1,5 s (meta < 60 s). A-12 = 12,5%, que incluye las fallas provocadas a propósito con `#falla-fuente` y `#falla-ia`.
- Revisión visual del checklist: **VISTO BUENO del PO (01/12/2026)**. Iteración 3B aprobada.
