# 01 · Registro de Decisiones de Arquitectura y Producto (ADR)

Proyecto **Rumbo** · Actualizado: 04/12/2026

## Decisiones aprobadas por el PO
| ID | Fecha | Decisión | Opción elegida | Motivo | Trade-offs aceptados |
|---|---|---|---|---|---|
| ADR-001 | 01/12/2026 | Enfoque del producto | Plan estratégico de marketing automatizado (posicionamiento + 4P + inversión) | Feedback del profesor en la exposición | Se deja la generación de reels a otro equipo |
| ADR-002 | 01/12/2026 | Rubro del MVP | Repostería en Lima | Acotar la validación | Otros rubros quedan fuera del MVP |
| ADR-003 | 01/12/2026 | Tipo de aplicación | Web responsive, primero escritorio | Sugerencia del profesor: trabajo desde la computadora | La experiencia móvil es secundaria |
| ADR-004 | 01/12/2026 | Monetización | Comisión sobre servicios de aliados + anuncios patrocinados | Decisión del PO | El % de comisión y la tarifa de anuncios siguen pendientes |
| ADR-005 | 01/12/2026 | Identidad visual | Guía de estilo v1 (índigo, terracota, crema; Plus Jakarta Sans + Inter) | Aprobada con las 26 pantallas | — |
| ADR-006 | 01/12/2026 | Exportación | Exportar el plan aprobado como megaprompt de 8 secciones, sin datos personales | Pedido del PO; sirve de insumo a otra IA | Se mantiene una plantilla de prompt adicional |
| ADR-007 | 01/12/2026 | Uso de GCP | GCP solo para la capa de IA, con capa gratuita y créditos de estudiante | Decisión del PO | El resto del stack va fuera de GCP |
| ADR-008 | 01/12/2026 | Arquitectura monolítica | **Descartada** | El profesor la considera la peor opción para el curso | Se reemplaza por D-01 (servicios + REST + eventos) |
| ADR-009 | 01/12/2026 | D-01 · Estilo de arquitectura (rehecha: el profesor descarta el monolito) | Arquitectura orientada a servicios: API Gateway REST + servicios independientes + eventos asíncronos | Recomendación aprobada por el PO | Más piezas que un monolito: 6 desplegables, contratos versionados y un broker de eventos (D-10). En Render Free cada servicio se apaga solo y despierta por separado, y las horas gratis se comparten entre servicios. Mitigación: monorepo con `docker compose` para la demo local y despertar los servicios antes de la demo en la nube. Cada servicio tiene su esquema propio en Neon (database-per-service lógico). |
| ADR-010 | 01/12/2026 | D-02 · Frontend | Next.js + TypeScript + Tailwind CSS | Recomendación aprobada por el PO | La curva de aprendizaje del App Router es mayor que la de una SPA. Se despliega gratis en Vercel (plan Hobby, uso no comercial). |
| ADR-011 | 01/12/2026 | D-03 · Backend | FastAPI (Python 3.12) + Pydantic v2 + SQLAlchemy 2 + Alembic | Recomendación aprobada por el PO | Usa dos lenguajes (TS en el front y Python en el back). El rendimiento es suficiente para el MVP. |
| ADR-012 | 01/12/2026 | D-04 · Base de datos | PostgreSQL en Neon (plan Free) | Recomendación aprobada por el PO | El cómputo se apaga tras 5 min de inactividad y no se puede desactivar en Free: el primer acceso es más lento (explica parte de la demora vista en la demo). Se mitiga con la pantalla de espera (RNF-04). |
| ADR-013 | 01/12/2026 | D-05 · Servicio de IA en GCP (ADR-007) | Vertex AI · Gemini (modelo Flash) con cuenta de servicio | Recomendación aprobada por el PO | Requiere crear el proyecto, habilitar la facturación con los créditos y configurar IAM. Las cuotas iniciales de cuentas nuevas pueden ser bajas. |
| ADR-014 | 01/12/2026 | D-06 · Fuente de datos de competencia (escaneo) | Gemini con «grounding» en Google Maps + dataset semilla de respaldo | Recomendación aprobada por el PO | Hay que verificar que el grounding con Maps esté disponible en la cuenta y región. Tiene un cupo gratuito mensual y luego es de pago por consulta. El dataset semilla hay que armarlo a mano (unos 30 negocios). |
| ADR-015 | 01/12/2026 | D-07 · Hosting (fuera de GCP) | Vercel (frontend) + Render (backend, plan Free) | Recomendación aprobada por el PO | Render Free apaga el servicio tras 15 min sin tráfico y despertarlo toma cerca de 1 minuto. Mantenerlo despierto con pings va contra sus reglas. Mitigación: abrirlo 2 min antes de la demo y mostrar pantalla de espera. |
| ADR-016 | 01/12/2026 | D-08 · Autenticación | Propia: JWT en cookie httpOnly + Argon2id + RBAC en FastAPI | Recomendación aprobada por el PO | Hay que implementar bien expiración, revocación y rate limit (incluido en HU-002 a HU-004). |
| ADR-017 | 01/12/2026 | D-09 · Telemetría y analítica (Bloque A) | Tabla `events` propia en Postgres + middleware de latencia + panel admin | Recomendación aprobada por el PO | Los gráficos y agregaciones hay que construirlos (ya están en el backlog). |
| ADR-018 | 01/12/2026 | D-10 · Broker de eventos (consecuencia de D-01) | Redis Streams en Upstash (plan Free) | Recomendación aprobada por el PO | Hay que vigilar la cuota de comandos: los consumidores esperan con `XREADGROUP BLOCK` de 30 s o más para no gastar comandos en sondeos. Si se excede, se pasa a pago por uso (USD 0.20 por 100 mil comandos). |
| ADR-019 | 04/12/2026 | Momento de generar el plan (HU-013) | Automático al terminar el análisis (mismo worker) + `POST /planes` de respaldo para análisis sin plan | Reduce A-02 (tiempo al primer plan) y el usuario no espera un clic más | El worker tarda unos 3 s más por análisis. Aprobada con el VISTO BUENO de la 3C |
| ADR-020 | 04/12/2026 | Cálculo de la inversión (HU-015, RN-03) | Por reglas, no por IA: monto = suma de las acciones del plan ≤ mínimo(presupuesto, 20% del capital); 15% del tope queda para promociones; retorno ×2,3 a ×3,2 | Explicable en la sustentación y verificable con pruebas; la IA no puede romper el tope | Los factores de retorno son supuestos: se calibran con el piloto (B-xx). Aprobada con el VISTO BUENO de la 3C |
| ADR-022 | 04/12/2026 | Cómo se arma el megaprompt (HU-017) | Plantilla determinista con los datos guardados, sin llamar a la IA; se borran correos y teléfonos de los textos libres | No inventa cifras, no cuesta créditos de GCP, responde en milisegundos y permite probar que no lleva datos personales (RN-06) | El texto es menos «redactado» que uno escrito por la IA; la IA de destino es la que redacta. Aprobada con el VISTO BUENO de la 4A |
| ADR-021 | 04/12/2026 | Conteo de RN-04 | 5 cambios (ajustes + regeneraciones) por plan y por día calendario de Lima; la primera versión y los intentos fallidos no cuentan | Coincide con el texto «límite diario de regeneraciones» y no castiga fallas de la IA | Un usuario puede crear otro plan ampliando el radio (nuevo análisis). Aprobada con el VISTO BUENO de la 3C |


## Decisiones pendientes (Iteración 1A)

Formato del megaprompt §3.2. La opción marcada **[RECOMENDADA]** es la sugerencia de Claude.

Todas las decisiones de la Iteración 1A están aprobadas.
