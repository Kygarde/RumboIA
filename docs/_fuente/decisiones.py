# -*- coding: utf-8 -*-
"""Decisiones de stack pendientes (Iteración 1A), formato A/B/C del megaprompt."""
D = [
("D-01", "Estilo de arquitectura (rehecha: el profesor descarta el monolito)", [
  ("Arquitectura orientada a servicios: API Gateway REST + servicios independientes + eventos asíncronos", True,
   "Cada dominio es un servicio desplegable aparte con su propio esquema de BD: `svc-identidad`, `svc-negocio`, `svc-inteligencia`, `svc-marketplace` y `svc-telemetria`. El frontend solo habla con un API Gateway REST, que valida el JWT, aplica rate limit y enruta. Las consultas y el CRUD van por REST síncrono. Los procesos largos (escaneo → análisis 4P → plan, de hasta 60 s) y los efectos secundarios (telemetría, comisiones) van por eventos asíncronos (`OnboardingCompletado`, `AnalisisGenerado`, `PlanAprobado`, `TrabajoCerrado`…). Es el patrón que resuelve justo el problema de las llamadas lentas a la IA.",
   "Más piezas que un monolito: 6 desplegables, contratos versionados y un broker de eventos (D-10). En Render Free cada servicio se apaga solo y despierta por separado, y las horas gratis se comparten entre servicios. Mitigación: monorepo con `docker compose` para la demo local y despertar los servicios antes de la demo en la nube. Cada servicio tiene su esquema propio en Neon (database-per-service lógico)."),
  ("Microservicios REST síncronos (sin eventos)", False,
   "Servicios separados que se llaman entre sí por HTTP. Más simple de entender y depurar.",
   "La generación del plan (hasta 60 s) bloquea la cadena de llamadas, y si un servicio duerme (cold start) falla toda la cadena. El acoplamiento temporal es alto."),
  ("Arquitectura 100% orientada a eventos con Event Sourcing y CQRS", False,
   "Máximo desacople y trazabilidad total: el estado se reconstruye desde los eventos.",
   "La complejidad es muy superior a lo que 3 personas pueden construir y probar en el ciclo (proyecciones, versionado de eventos, consistencia eventual en todas las vistas). Hay riesgo alto de no cerrar el MVP."),
]),
("D-02", "Frontend", [
  ("Next.js + TypeScript + Tailwind CSS", True,
   "Rutas por archivo, SSR para la landing (SEO de marketing), tipado estricto y Tailwind para replicar exacto la guía de estilo (tokens HEX, radios, espaciado de 8 px).",
   "La curva de aprendizaje del App Router es mayor que la de una SPA. Se despliega gratis en Vercel (plan Hobby, uso no comercial)."),
  ("React + Vite (SPA) + TypeScript + Tailwind", False,
   "Más simple y rápido de arrancar. Despliega como sitio estático en cualquier hosting.",
   "Sin SSR: la landing pierde SEO. El ruteo y el manejo de datos se arman a mano."),
]),
("D-03", "Backend", [
  ("FastAPI (Python 3.12) + Pydantic v2 + SQLAlchemy 2 + Alembic", True,
   "Python es el lenguaje que mejor maneja el equipo y el ecosistema natural de IA y datos. Pydantic da tipado estricto y validación. FastAPI genera OpenAPI automáticamente (RNF-19). Alembic cubre las migraciones versionadas que exige el megaprompt.",
   "Usa dos lenguajes (TS en el front y Python en el back). El rendimiento es suficiente para el MVP."),
  ("NestJS (TypeScript) + Prisma", False,
   "Un solo lenguaje en todo el stack. Arquitectura por módulos muy estructurada.",
   "Más boilerplate. El SDK y los ejemplos de IA/datos son más fuertes en Python."),
]),
("D-04", "Base de datos", [
  ("PostgreSQL en Neon (plan Free)", True,
   "El equipo ya lo usó. Es Postgres estándar (FK, índices, JSONB para el payload de eventos) y tiene ramas para un entorno de pruebas. El plan Free incluye 100 CU-hora de cómputo por proyecto al mes y 1 GB de almacenamiento.",
   "El cómputo se apaga tras 5 min de inactividad y no se puede desactivar en Free: el primer acceso es más lento (explica parte de la demora vista en la demo). Se mitiga con la pantalla de espera (RNF-04)."),
  ("Supabase (Postgres gestionado)", False,
   "También es Postgres, con panel visual y almacenamiento de archivos incluido.",
   "Hay que migrar de proveedor y aprender otra consola. Sus servicios extra (auth, storage) se solapan con lo que se construye en el backend."),
]),
("D-05", "Servicio de IA (ADR-007) · revisada el 04/12/2026", [
  ("Gemini API (Google AI Studio, nivel gratuito) con API key", True,
   "No pide tarjeta ni facturación. La key vive en la variable de entorno de usuario `GEMINI_API_KEY` de Windows y llega al contenedor por el entorno, nunca por un archivo del repo. El adaptador `GeminiProvider` usa solo la librería estándar y la capa de servicios no cambia. Las pruebas y el QA siguen con `FakeAIProvider`.",
   "Límites de uso bajos (por minuto y por día, por proyecto). En el nivel gratuito Google usa los prompts para mejorar sus productos: no se envía el nombre del negocio ni datos personales (RN-06), y el piloto SUS debe usar datos de demostración. Sin grounding con Google Maps (ver ADR-014)."),
  ("Vertex AI · Gemini Flash con cuenta de servicio", False,
   "Los datos no se usan para entrenar y tiene grounding con Google Maps para el radar.",
   "Requiere créditos o facturación. El PO no tiene créditos educativos, y la prueba de US$300 de Google Cloud exige un prepago de PEN 100 que el PO rechazó (04/12/2026). El crédito de US$300 no cubre la Gemini API de AI Studio."),
]),
("D-06", "Fuente de datos de competencia (escaneo) · revisada el 04/12/2026", [
  ("Dataset semilla de Lima Norte, etiquetado «Datos de demostración»", True,
   "30 reposterías ficticias con precio y calificación, deterministas. El radar, la amenaza, el posicionamiento y el 4P funcionan siempre, sin costo y sin cuota. La fuente entra por el puerto `FuenteCompetencia`: cambiarla después no toca la capa de servicios.",
   "No muestra competidores reales. El grounding con Google Maps no está disponible en el nivel gratuito de la Gemini API. Alternativa evaluada para después de la 4B: Foursquare Places (US$200 de crédito mensual sin tarjeta), solo si devuelve reposterías de Lima Norte con calificación."),
  ("Gemini con grounding en Google Maps", False,
   "Datos reales de negocios cercanos con el mismo modelo.",
   "Solo en el nivel pago de la Gemini API o en Vertex AI: requiere tarjeta y facturación (ver ADR-013)."),
  ("OpenStreetMap (Overpass API)", False,
   "Es gratuito y no usa key.",
   "OSM casi nunca tiene precios ni calificaciones en Lima: la amenaza y el 4P no se podrían calcular. No se mezclan nombres reales con calificaciones inventadas."),
]),
("D-07", "Hosting (fuera de GCP)", [
  ("Vercel (frontend) + Render (backend, plan Free)", True,
   "El equipo ya desplegó en Render. Vercel despliega Next.js sin configuración. Costo $0.",
   "Render Free apaga el servicio tras 15 min sin tráfico y despertarlo toma cerca de 1 minuto. Mantenerlo despierto con pings va contra sus reglas. Mitigación: abrirlo 2 min antes de la demo y mostrar pantalla de espera."),
  ("Vercel + Render Starter (de pago)", False,
   "Elimina el apagado por inactividad.",
   "Cuesta alrededor de USD 7 al mes por servicio."),
]),
("D-08", "Autenticación", [
  ("Propia: JWT en cookie httpOnly + Argon2id + RBAC en FastAPI", True,
   "Control total del RBAC por rol (emprendedor, aliado, admin), sin dependencias externas y demostrable ante el profesor (OWASP, RNF-05 a RNF-07).",
   "Hay que implementar bien expiración, revocación y rate limit (incluido en HU-002 a HU-004)."),
  ("Proveedor externo (Auth.js / Clerk)", False,
   "Menos código de seguridad propio.",
   "Otra dependencia y otra cuenta. Los roles personalizados igual se manejan en el backend."),
]),
("D-09", "Telemetría y analítica (Bloque A)", [
  ("Tabla `events` propia en Postgres + middleware de latencia + panel admin", True,
   "Los datos están en la misma BD, se consultan con SQL y alimentan el panel de la HU-025 en vivo durante la demo. Sin terceros ni cookies de rastreo.",
   "Los gráficos y agregaciones hay que construirlos (ya están en el backlog)."),
  ("PostHog (cloud)", False,
   "Embudos y dashboards ya hechos.",
   "Los datos quedan fuera del sistema, el panel propio pierde protagonismo en la sustentación y se agrega otra dependencia."),
]),
("D-10", "Broker de eventos (consecuencia de D-01)", [
  ("Redis Streams en Upstash (plan Free)", True,
   "Broker real con grupos de consumidores (cada servicio lee su stream), reintentos y confirmación (XACK). El plan Free es permanente: 256 MB y 500 mil comandos al mes, sin tarjeta. No es de Google, así que respeta ADR-007.",
   "Hay que vigilar la cuota de comandos: los consumidores esperan con `XREADGROUP BLOCK` de 30 s o más para no gastar comandos en sondeos. Si se excede, se pasa a pago por uso (USD 0.20 por 100 mil comandos)."),
  ("Patrón Transactional Outbox en Postgres (tabla `outbox` + worker que sondea)", False,
   "Cero infraestructura nueva y garantía de que el evento se publica solo si la transacción se confirmó.",
   "Sondear la BD impide que Neon se apague (consume CU-horas del plan Free). Además se ve menos como «orientado a eventos» en la sustentación."),
  ("Google Cloud Pub/Sub", False,
   "Broker gestionado de nivel empresarial.",
   "Contradice ADR-007 (Google solo para la IA). Habría que reabrir esa decisión."),
]),
]

APROBADAS = {"D-01","D-02","D-03","D-04","D-05","D-06","D-07","D-08","D-09","D-10"}

def aprobadas():
    """Filas ADR de las decisiones aprobadas (opción recomendada)."""
    filas = []
    for i, (id, nombre, ops) in enumerate([d for d in D if d[0] in APROBADAS]):
        n, _, just, cons = next(o for o in ops if o[1])
        filas.append((f"ADR-{9+i:03d}", f"{id} · {nombre}", n, cons))
    return filas

def md():
    out = ["## Decisiones pendientes (Iteración 1A)\n", "Formato del megaprompt §3.2. La opción marcada **[RECOMENDADA]** es la sugerencia de Claude.\n"]
    for id, nombre, ops in [d for d in D if d[0] not in APROBADAS]:
        out.append(f"### Decisión requerida: {id} · {nombre}")
        for i, (n, rec, just, cons) in enumerate(ops):
            out.append(f"* **Opción {'ABC'[i]} — {n}**{' `[RECOMENDADA]`' if rec else ''}")
            out.append(f"  * **Justificación técnica y estratégica:** {just}")
            out.append(f"  * **Consecuencias y trade-offs:** {cons}")
        out.append("* **Pregunta de cierre:** ¿Qué opción apruebas para registrarla en el ADR y continuar?\n")
    return "\n".join(out)
