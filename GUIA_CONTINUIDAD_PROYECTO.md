# Rumbo · Guía de continuidad del proyecto

> **Para quién es:** para el PO (Giancarlo) cuando abra una sesión nueva de Claude, y para César y Ernesto cuando clonen el repositorio.
> **Qué resuelve:** con esta guía cualquiera retoma el desarrollo sin la conversación original: qué es el producto, qué está hecho, cómo trabajamos, cómo se corre, cómo se agrega una iteración y qué falta.
> **Actualizada:** 05/12/2026, al cierre de la Iteración 6 (Rumbo en la nube).
> **Repositorio:** https://github.com/Kygarde/RumboIA · rama más reciente: `iteracion-4b` (ver el commit en `logs/publicar.log`).

---

## Índice
1. [Resumen del producto en 1 minuto](#1-resumen-del-producto-en-1-minuto)
2. [Estado al 04/12/2026](#2-estado-al-04122026)
3. [Cómo trabajamos (protocolo por etapas con VISTO BUENO)](#3-cómo-trabajamos-protocolo-por-etapas-con-visto-bueno)
4. [Reglas que no se rompen](#4-reglas-que-no-se-rompen)
5. [Mapa del repositorio y de la documentación](#5-mapa-del-repositorio-y-de-la-documentación)
6. [Cómo levantarlo en una PC con Windows](#6-cómo-levantarlo-en-una-pc-con-windows)
7. [Arquitectura en concreto](#7-arquitectura-en-concreto)
8. [Receta: cómo se construye una iteración](#8-receta-cómo-se-construye-una-iteración)
9. [Convenciones de código, datos y textos](#9-convenciones-de-código-datos-y-textos)
10. [Pendientes: qué falta y en qué orden](#10-pendientes-qué-falta-y-en-qué-orden)
11. [Bugs, problemas resueltos y lecciones](#11-bugs-problemas-resueltos-y-lecciones)
12. [Prompt para arrancar una sesión nueva de Claude](#12-prompt-para-arrancar-una-sesión-nueva-de-claude)
13. [Guía rápida para César y Ernesto](#13-guía-rápida-para-césar-y-ernesto)
14. [Material de la presentación de avance](#14-material-de-la-presentación-de-avance)
15. [Glosario](#15-glosario)

---

## 1. Resumen del producto en 1 minuto
- **Curso:** Desarrollo Adaptativo e Integrado, Ingeniería de Sistemas, UNI (2026-2). Equipo: **Giancarlo Aguirre** (Product Owner y backend), **César Dionicio** (frontend y UX) y **Ernesto Salazar** (IA, métricas y documentación).
- **Producto:** **Rumbo**, «Tu plan de marketing, listo en minutos». Es una web responsive que arma un **plan estratégico de marketing automatizado** para microemprendedores. El MVP es para repostería en Lima.
- **Flujo:** el emprendedor completa un onboarding de 4 pasos: negocio, catálogo con costo y precio, capital y meta, zona en el mapa. Luego el sistema:
  1. escanea la competencia cercana;
  2. la clasifica por amenaza;
  3. ubica al negocio en una matriz de precio contra calidad;
  4. diagnostica las **4P**;
  5. genera un plan de 4 semanas con **cuánto invertir según su capital**. El usuario lo valida con **«¿Te parece este plan? Sí / Ajustar / Regenerar»**.
  6. Al final exporta un **megaprompt** de 8 secciones para usarlo en otra IA. El contenido para redes lo hace otro grupo.
- **Monetización:** el emprendedor no paga (RN-07). Los **aliados** (proveedores de fotografía, empaques, delivery, imprenta) pagan de dos formas:
  - una **comisión de 10%** solo por trabajos cerrados (RN-01);
  - **anuncios patrocinados** desde S/ 20 por semana, siempre etiquetados y sin alterar el análisis (RN-02 y RN-05).
- **Origen:** feedback del profesor en la exposición anterior (transcripción en `transcripcionfeedbackExpo.pdf` y resumen accionable en `00_CONTEXTO_PROYECTO.md`). Pidió:
  - valor de negocio claro;
  - foco en el plan estratégico con posicionamiento y 4P;
  - montos de inversión según el capital;
  - ciclo «¿te parece?»;
  - **ágil completo**: stakeholders, procesos, historias, división de tareas y métricas.
- **Megaprompt original:** `megapromptdeverdad.md` en la raíz de la carpeta. Define la rúbrica: HU INVEST con Gherkin, RNF, matriz de métricas, trazabilidad, ADR y QA gates.

---

## 2. Estado al 04/12/2026

### 2.1 Iteraciones
| Iteración | Contenido | HU | SP | Estado | Rama |
|---|---|---|---|---|---|
| 0 | UX/UI v1 (26 pantallas) y delta v1.1 (megaprompt) | — | — | Aprobada | `develop` |
| 1A | Backlog (27 HU), RNF, métricas, valor y modelo de negocio, ADR de stack | — | — | Aprobada | `develop` |
| 1B | Arquitectura, modelo de datos, contratos OpenAPI y eventos, plan de pruebas | — | — | Aprobada | `develop` |
| **2** | Registro, login, roles, logout y panel de métricas | HU-001 a 004, HU-025 | 17 | **Aprobada** · QA 15/15 | `iteracion-2` |
| **3A** | Onboarding en 4 pasos (svc-negocio, pantallas 04–07) | HU-005 a 008 | 13 | **Aprobada** · QA 17/17 | `iteracion-3a` |
| **3B** | Escaneo, radar, posicionamiento y 4P (svc-inteligencia, pantallas 08, 10, 11, 12, 25) | HU-009 a 012 | 23 | **Aprobada** · QA 17/17 | `iteracion-3b` |
| **3C** | Plan estratégico, «¿te parece?», inversión y promociones (pantallas 13–16) | HU-013 a 016 | 21 | **Aprobada** · QA 16/16 | `iteracion-3c` |
| **4A** | Megaprompt de 8 secciones con historial y ventas contra la meta (pantallas 19 y 26) | HU-017 a 019 | 12 | **Aprobada** · QA 16/16 | `iteracion-4a` |
| **4B** | Marketplace, cotizaciones, anuncios y moderación (pantallas 17, 18, 20, 21, 22) | HU-020 a 024 | 21 | **Aprobada** · QA 19/19 | `iteracion-4b` |
| **5** | Estados vacíos y de error, configuración y eliminación de cuenta (pantallas 23, 24, 25) | HU-026, HU-027 | 5 | **Aprobada** · QA 10/10 | `iteracion-5` |
| **6** | Despliegue (Render, Vercel, Neon, Upstash) con la Gemini API | — (técnica) | — | **Aprobada** · QA nube 15/15 y 10/10 | `iteracion-6` |

**Avance:** 27 de 27 HU y **112 de 112 SP (100%)**. Velocidad: 17, 13, 23, 21, 12, 21 y 5 SP.

### 2.2 Ramas en GitHub
Cada rama sale de la anterior: `develop` (hasta 1B, `0b78112`) → `iteracion-2` (`07ee534`) → `iteracion-3a` (`59dd599`) → `iteracion-3b` (`2ebd658`) → `iteracion-3c` (`584c0c3`) → `iteracion-4a` (`740e58a`) → `ajuste-gemini` (`932b56a`) → `iteracion-4b`. Nota: `932b56a` contiene el ajuste de Gemini aunque su mensaje repite el de la 4A (se corrió `PUBLICAR_ITERACION_4A.bat` por error); también quedó en `iteracion-4a`. No se reescribe el historial.
- **`main` nunca se toca.**
- **Pendiente:** abrir un pull request de `iteracion-4b` hacia `develop` antes de la entrega final, porque `develop` sigue en la 1B. Ver §10.

### 2.3 Calidad medida en la PC del PO
| Medición | Valor |
|---|---|
| Pruebas unitarias | identidad 14, telemetría 7, gateway 6, negocio 35, inteligencia 65, web (vitest) con reglas de onboarding, análisis y plan (cobertura de la lógica 92–97% en la Iteración 2) |
| QA de punta a punta | `qa_iteracion_2.py` 15/15 · `qa_iteracion_3a.py` 17/17 · `qa_iteracion_3b.py` 17/17 · `qa_iteracion_3c.py` 16/16 (se corren los 4 en cada arranque) |
| A-09 latencia p95 de la API | 218–234 ms (meta < 800 ms) |
| A-10 latencia p95 de la IA | 1,5 s con el proveedor fake (meta < 60 s) |
| A-11 errores 5xx | 0% (meta < 1%) |
| A-12 fallo de la IA | 12,5%. Solo incluye las fallas provocadas a propósito por el QA (`#falla-fuente`, `#falla-ia`) |
| A-02 tiempo al primer plan | 0,2 min (plan listo 10,9 s después del onboarding; meta ≤ 10 min) |
| Bugs abiertos | Ninguno |

---

## 3. Cómo trabajamos (protocolo por etapas con VISTO BUENO)
Este es el **método de trabajo acordado**. Hay que respetarlo en cualquier sesión nueva, sea de Claude o de un compañero.

### 3.1 Ciclo de cada iteración
1. **El PO pide la iteración.** Puede ser con la palabra «sigue».
2. **Quien desarrolla (Claude o un integrante) construye en etapas:**
   1. lee las HU y los Gherkin en `docs/02_BACKLOG_HU.md` y las pantallas de referencia en `Rumbo_25_pantallas_ChatGPT/`;
   2. hace **backend**: servicio, migración, eventos y pruebas unitarias;
   3. hace **infra**: docker compose, gateway, contrato OpenAPI y CI;
   4. hace **web**: pantallas con fidelidad a las referencias;
   5. escribe el **QA automático** `scripts/qa_iteracion_X.py` y el checklist `docs/qa/QA_ITERACION_X.md`;
   6. actualiza la **documentación**: estado del backlog, `04_ESTADO_PROYECTO.md` y el modelo de datos si cambió;
   7. crea el **`PUBLICAR_ITERACION_X.bat`**.
3. **Copia los archivos** a la carpeta de la PC y avisa en 1 mensaje corto: qué hay, qué se probó, qué no se pudo probar y qué hacer.
4. **El PO hace doble clic en `INICIAR_RUMBO.bat`.** Reconstruye Docker y corre **todos** los QA: la iteración nueva y la regresión de las anteriores. Luego escribe **«listo»**.
5. **Quien desarrolla lee `logs/qa_iteracion_*.log` y `logs/docker_logs.log`**, corrige lo que falle y registra el resultado en `docs/qa/QA_ITERACION_X.md`.
6. **El PO revisa la web** con el checklist (unos 5 minutos) y escribe **«VISTO BUENO»**. Sin esas palabras no se avanza.
7. Tras el VISTO BUENO se marcan las HU como **Aprobada** en `docs/_fuente/datos_backlog.py`, se regeneran los documentos y se actualiza «Iteración actual».
8. **El PO hace doble clic en `PUBLICAR_ITERACION_X.bat`** (commit y push a la rama `iteracion-X`) y escribe «listo».
9. Se verifica `logs/publicar.log`: commit, rama, push y que no se subieron secretos. Luego se propone la siguiente iteración.

### 3.2 Reparto de tareas
- **El PO** solo valida visualmente, da los VISTO BUENO y ejecuta los `.bat`: arranque, publicación e instalación de Docker.
- **Claude** escribe el código, los documentos y los scripts, y los copia a `C:\Users\Administrador\Documents\TRABAJOFINALRAMOS`.
  - No puede escribir en las terminales de la PC (la terminal es solo de clic) y su VM local no arranca por falta de disco: necesita 17 GB.
  - Por eso **todo se ejecuta con `.bat` de doble clic**.
- **Inicio de sesión en GitHub:** siempre lo hace el PO en la ventana del navegador o de Git.

### 3.3 Estilo de comunicación con el PO
- Español neutro, frases cortas, respuestas al grano y datos concretos. Nada de lenguaje de anuncio.
- Si el PO pide una decisión, se le da **una sola recomendación**, no tres opciones.
- Cada entrega termina con **qué hacer ahora**, en pasos numerados.
- Las decisiones de producto o arquitectura nuevas se registran como **ADR** en `docs/_fuente/decisiones.py`.

### 3.4 Palabras clave del flujo
| El PO escribe | Significa |
|---|---|
| «sigue» | Empieza la siguiente iteración o etapa |
| «listo» | Terminó de ejecutar el `.bat`: revisa los logs |
| «VISTO BUENO» | Aprobada: marca las HU, actualiza los docs y prepara la publicación |
| «traspaso» | Genera un resumen para continuar en otra sesión (skill `traspaso-sesion`) |

---

## 4. Reglas que no se rompen
1. **Nunca se sube** `.env`, llaves (`*.pem`, `*-gcp.json`) ni `logs/`. `publicar.ps1` cancela el push si los detecta, y `.gitignore` los excluye junto con `Claude outputs/`.
2. **Nunca se hace push ni merge a `main`.** `publicar.ps1` rechaza `main` y `master`.
3. **Credenciales:** nadie pide ni escribe contraseñas en el chat. Para GCP, el PO pasa **solo el ID del proyecto**, nunca la llave.
4. **Ningún servicio lee la base de datos de otro.** Lo que necesita llega en un evento o por REST (regla de oro, `06_ARQUITECTURA.md`).
5. **Anti-IDOR:** todo recurso con dueño se resuelve desde el token. Si no es del usuario, la respuesta es **404**, igual que un id inexistente.
6. **Los documentos `docs/01..08` se generan**: se editan los archivos de `docs/_fuente/` y se corre `python generar_docs.py`, nunca los `.md` a mano. Lo mismo con los contratos: `contracts/_fuente/generar_contratos.py`.
7. **Sin datos personales en eventos ni en el megaprompt** (RN-06 y Ley 29733). `rumbo_common.eventos.CAMPOS_PROHIBIDOS` lo valida.
8. **Honestidad en la demo:** los competidores del dataset semilla son **ficticios** y la web los marca como «Datos de demostración». No se presentan como datos reales.

---

## 5. Mapa del repositorio y de la documentación
```
TRABAJOFINALRAMOS/
├── megapromptdeverdad.md            ← megaprompt original (rúbrica)
├── 00_CONTEXTO_PROYECTO.md          ← contexto y feedback del profesor resumido
├── GUIA_CONTINUIDAD_PROYECTO.md     ← ESTE archivo
├── README.md
├── INICIAR_RUMBO.bat                ← levanta todo con IA fake y corre los QA (scripts/windows/iniciar.ps1)
├── INICIAR_RUMBO_GEMINI.bat         ← levanta todo con la Gemini API real y corre scripts/prueba_gemini.py
├── DETENER_RUMBO.bat                ← apaga los contenedores
├── INSTALAR_DOCKER.bat              ← instala Docker Desktop con winget
├── PUBLICAR_ITERACION_2/3A/3B/3C/4A/4B/5.bat ← commit y push de cada iteración (scripts/windows/publicar.ps1)
├── apps/web/                        ← Next.js 15.5.29 + TypeScript + Tailwind 3.4
│   ├── src/app/<ruta>/page.tsx      ← una carpeta por pantalla (login, registro, onboarding, analisis, radar…)
│   ├── src/components/              ← ui/ (Controles, Icono), app/AppShell, onboarding/, analisis/, plan/
│   ├── src/lib/                     ← api.ts (fetch con CSRF), reglas.ts, onboarding.ts, analisis.ts, plan.ts, leaflet.ts
│   ├── src/middleware.ts            ← rutas protegidas (redirige a /login sin cookie)
│   └── tests/                       ← vitest de las reglas puras
├── services/
│   ├── gateway/        (8000)       ← única puerta: JWT, roles, CSRF, rate limit, correlation-id, proxy
│   ├── identidad/      (8001)       ← HU-001..004: usuarios, sesiones, Argon2id, JWT RS256
│   ├── negocio/        (8002)       ← HU-005..008: perfil, catálogo, finanzas, zona, onboarding
│   ├── inteligencia/   (8003)       ← HU-009..019: API + worker; análisis, plan, inversión, promociones, megaprompt, IA (fake o Gemini), dataset semilla
│   ├── marketplace/    (8004)       ← HU-020..024: API + worker; aliados, cotizaciones, comisiones, anuncios, moderación
│   └── telemetria/     (8006)       ← HU-025: API + worker; guarda eventos y calcula KPI
├── packages/rumbo_common/           ← errores RFC 9457, eventos, bus Redis Streams, JWT, logs, utilidades FastAPI
├── contracts/
│   ├── openapi/gateway-v1.yaml      ← contrato REST (55 endpoints)
│   ├── eventos/*.schema.json        ← 20 eventos + catalogo.md
│   └── _fuente/generar_contratos.py ← FUENTE del contrato (editar aquí)
├── infra/
│   ├── docker-compose.yml           ← postgres, redis, 5 servicios, 4 workers, gateway, web
│   └── postgres/init/               ← crea un rol y un esquema por servicio (solo en el primer arranque del volumen)
├── scripts/
│   ├── generar_llaves_jwt.py        ← crea .env con llaves RS256
│   ├── qa_iteracion_2.py / 3a / 3b / 3c / 4a / 4b ← QA de punta a punta (solo librería estándar)
│   ├── prueba_gemini.py             ← prueba real: 1 análisis y 1 plan con la Gemini API
│   └── windows/ (iniciar.ps1, publicar.ps1, ci.yml)
├── docs/
│   ├── 01_ADR_DECISIONES.md         ← decisiones (ADR-001…)
│   ├── 02_BACKLOG_HU.md             ← stakeholders, proceso, épicas, 27 HU con Gherkin, RNF, DoD, división de tareas
│   ├── 03_METRICAS_Y_TRAZABILIDAD.md← 22 KPI (A-01..A-16, B-01..B-06), sustento, protocolo piloto, trazabilidad
│   ├── 04_ESTADO_PROYECTO.md        ← estado vivo y reportes por iteración
│   ├── 05_VALOR_Y_MODELO_NEGOCIO.md ← problema con datos, propuesta de valor, alternativas, RN-01..07, Lean Canvas
│   ├── 06_ARQUITECTURA.md · 07_MODELO_DATOS.md · 08_PLAN_ITERACIONES_Y_PRUEBAS.md
│   ├── _fuente/                     ← FUENTE de los docs: datos_backlog.py (HU y ESTADO), decisiones.py, valor.py, doc_1b.py, generar_docs.py
│   ├── modelo_datos/                ← esquema_v1.sql (SQL de referencia), ER por servicio (.mmd y .png), generar_er.py
│   ├── arquitectura/                ← diagramas Mermaid y PNG
│   ├── qa/QA_ITERACION_2/3A/3B/3C/4A/4B/5.md ← kit de QA, credenciales, checklist y resultado
│   ├── guias/GEMINI_API.md          ← IA real con la Gemini API: key, uso, límites y errores (TT-06)
│   └── presentacion/                ← material del avance: prompt del PPT, prototipo HTML y capturas
├── design/ux-ui-v1, ux-ui-v1.1      ← guía de estilo y prompts de las pantallas
└── Rumbo_25_pantallas_ChatGPT/      ← 26 pantallas de referencia (01 landing … 26 exportar megaprompt)
```

**Pantallas de referencia → ruta web:**

| Pantalla | Ruta web |
|---|---|
| 01 | `/` |
| 02 | `/registro` |
| 03 | `/login` |
| 04–07 | `/onboarding` |
| 08 | `/analisis` |
| 09 | `/inicio` |
| 10 | `/radar` |
| 11 | `/posicionamiento` |
| 12 | `/analisis-4p` |
| 13 | `/plan` |
| 14 | ajuste dentro de `/plan` |
| 15 | `/inversion` |
| 16 | `/promociones` |
| 17–18 | `/aliados` |
| 19 | `/metricas` |
| 20–21 | `/aliado` |
| 22 | `/admin` |
| 23 | `/cuenta` |
| 24 | estado vacío en `/inicio` |
| 25 | error del análisis |
| 26 | exportar megaprompt |

---

## 6. Cómo levantarlo en una PC con Windows
### 6.1 Requisitos (una sola vez)
1. **Docker Desktop:** `INSTALAR_DOCKER.bat` (usa winget). Si aparece «Virtualization is disabled in firmware», activa la virtualización en la BIOS: SVM en AMD, Intel VT-x en Intel.
2. **Python 3.12+** con `pip install cryptography`. Lo usa `generar_llaves_jwt.py`; el `.bat` lo intenta solo.
3. **Git**, con sesión iniciada en GitHub por el propio usuario.

### 6.2 Día a día
| Acción | Cómo |
|---|---|
| Levantar todo y correr los QA | Doble clic en `INICIAR_RUMBO.bat` (IA fake) |
| Probar con la IA real | Doble clic en `INICIAR_RUMBO_GEMINI.bat`. Log en `logs/iniciar_gemini.log` y `logs/prueba_gemini.log` |
| Apagar | `DETENER_RUMBO.bat` |
| Web | http://localhost:3000 |
| Swagger de cada servicio | http://localhost:8001/docs, :8002/docs, :8003/docs, :8006/docs |
| Logs | Carpeta `logs/`: `iniciar.log`, `docker_build.log`, `docker_logs.log` y `qa_iteracion_*.log` |
| Borrar la BD y empezar de cero | `docker compose -f infra/docker-compose.yml down -v`. Se pierde todo y el script de roles vuelve a correr |

`INICIAR_RUMBO.bat` hace, en orden:
1. revisa Docker y Python;
2. crea `.env` y las llaves si no existen;
3. copia `scripts/windows/ci.yml` a `.github/workflows/` si cambió;
4. corre `docker compose up --build -d`;
5. espera el health del gateway, negocio, inteligencia y la web;
6. corre los 4 QA con UTF-8.

### 6.3 Cuentas de prueba (seed)
Las tres usan la contraseña `Rumbo2026!` (variable `SEED_PASSWORD`).

| Correo | Rol |
|---|---|
| `admin@rumbo.pe` | administrador |
| `emprendedor@rumbo.pe` | emprendedor |
| `aliado@rumbo.pe` | aliado |

Para ver el flujo completo **crea una cuenta nueva de emprendedor**: al registrarte entras directo al paso 1 del onboarding.

### 6.4 Marcas de prueba del análisis (solo con `IA_PROVEEDOR=fake`)
| Si el nombre del negocio contiene… | Pasa esto | Sirve para |
|---|---|---|
| `#falla-fuente` | La búsqueda de competencia falla en el **primer** intento: ANL-504 | HU-009 esc. 3 y «Reintentar» |
| `#falla-ia` | La IA devuelve JSON inválido 2 veces en el **primer** intento: ANL-IA | HU-012 esc. 3 y A-12 |

| `#sin-resenas` | Los competidores del dataset no traen reseñas | HU-016 esc. 3 |

Para probar sin competidores (HU-009 esc. 2), usa un radio de **0,5 km**.

---

## 7. Arquitectura en concreto
### 7.1 Estilo
**SOA** con API Gateway REST y eventos asíncronos. El monolito se descartó (ADR-008) porque el profesor lo consideró la peor opción. Cada servicio tiene las mismas capas:
- `api/`: routers FastAPI;
- `schemas/`: Pydantic;
- `services/`: casos de uso puros, sin FastAPI ni SQLAlchemy, con `entidades.py`, `reglas.py` y `puertos.py` (interfaces);
- `repositories/`: SQLAlchemy;
- `models/`: ORM;
- `core/`: configuración e inyección;
- `migrations/`: Alembic;
- `tests/unit` con dobles en memoria y `tests/integration`.

### 7.2 Stack
- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic.
- **Base de datos:** PostgreSQL 16, con un **esquema y un rol por servicio**. En la nube será Neon.
- **Bus de eventos:** Redis Streams (Upstash en la nube).
- **Web:** Next.js 15.5.29, React 19, Tailwind 3.4. Mapa con Leaflet y OpenStreetMap cargados desde unpkg con SRI. Si no cargan en 8 s, se usa el distrito.
- **IA:** Gemini API de AI Studio, nivel gratuito (`GeminiProvider`, ADR-013) o `FakeAIProvider` en el QA, según `IA_PROVEEDOR`. El radar usa un dataset semilla (ADR-014). Guía: `docs/guias/GEMINI_API.md`.

### 7.3 Seguridad implementada
- **JWT RS256** en la cookie httpOnly `rumbo_session` (24 h). Identidad firma; los demás solo verifican con la llave pública.
- **Contraseñas** con Argon2id. Tras 5 intentos fallidos, la cuenta se bloquea 15 minutos (423).
- **CSRF:** las escrituras deben llevar la cabecera `X-Requested-With: rumbo-web`. `lib/api.ts` la pone sola.
- **Rate limit:** 60 pedidos por minuto por IP; más bajo en las rutas de IA (`RUTAS_IA` en `services/gateway/app/rutas.py`).
- **Errores:** formato RFC 9457 (`problem+json`) con `codigo` y `errores[{campo, mensaje}]`.
- **Roles:** `exigir_rol` y `exigir_dueno` (anti-IDOR) en `rumbo_common/seguridad.py`.

### 7.4 Eventos (Redis Streams)
**Sobre de cada evento:** `event_id`, `type`, `producer`, `correlation_id`, `user_id`, `occurred_at`, `data`.

**Lectura:** `XREADGROUP BLOCK 30s`. Los eventos que fallan van a la cola muerta `rumbo.dlq`. La idempotencia se controla con la tabla `eventos_procesados(event_id)` de cada consumidor.

| Evento | Productor | Consumidor | Estado |
|---|---|---|---|
| UsuarioRegistrado, SesionIniciada, LoginFallido | identidad | telemetría | Hecho |
| RequestCompletado | gateway | telemetría (A-09, A-11) | Hecho |
| OnboardingPasoCompletado | negocio | telemetría (A-01, embudo) | Hecho |
| OnboardingCompletado (lleva el **snapshot** de los datos) | negocio | **inteligencia-worker**, telemetría | Hecho |
| AnalisisCompletado, AnalisisFallido, LlamadaIARealizada | inteligencia | telemetría (A-10, A-12, embudo) | Hecho |
| PlanGenerado, PlanAprobado | inteligencia | telemetría (A-02, A-03, A-04); negocio en la 4 (HU-019) | Hecho |
| MegapromptExportado | inteligencia | telemetría | 4 |
| VentaRegistrada, NegocioActualizado, UsuarioEliminado | negocio, identidad | varios | 4 y 5 |
| CotizacionSolicitada, TrabajoCerrado, AnuncioRevisado, AnuncioInteraccion | marketplace | telemetría | 4 |

**Ojo:** un consumidor nuevo se crea con el grupo en `0`, así que **procesa todo el historial del stream** en su primer arranque. Así le aparecieron análisis a las cuentas de prueba de la 3A.

### 7.5 Análisis (svc-inteligencia) en detalle
1. `POST /negocio/onboarding/completar` publica `OnboardingCompletado` con `analisis_id` y el snapshot.
2. El worker (`app/consumidor.py`) llama a `recibir_onboarding` (idempotente) y luego a `ejecutar`, que corre 4 etapas:
   1. **Escaneo:** `FuenteCompetencia.buscar`. El dataset semilla tiene 30 reposterías ficticias y es determinista: `floor(1.12 · π · r²)` competidores, así que 2 km da 14 y 0,5 km da 0.
   2. **Amenaza:** 40% cercanía + 35% precio parecido + 25% calificación. Alta si es ≥ 0.62 y media si es ≥ 0.45.
   3. **Posicionamiento:** x es el percentil del precio en la zona; y es la calidad, `(calificación − 3) / 2 × 100`. Como el emprendedor aún no tiene reseñas, su y es el promedio de la zona. Hay 4 cuadrantes. Es «referencial» si menos de 3 competidores publican precio. La lectura la escribe la IA.
   4. **Diagnóstico 4P:** la IA devuelve JSON y `reglas.leer_diagnostico` lo valida con Pydantic. Si es inválido se reintenta **1 vez**; si falla de nuevo, el análisis queda en ANL-IA.
3. Cada etapa guarda su avance (`analisis.etapa`) y la pantalla 08 lo lee cada 1,2 s.
4. «Reintentar» y «Ampliar radio» corren en `BackgroundTasks` de la API. Ampliar crea un análisis nuevo con el mismo snapshot.
5. Los prompts reales para Gemini ya están escritos en `app/services/prompts.py`. El fake recibe el mismo contexto y responde con el mismo formato.

### 7.6 Plan (svc-inteligencia, Iteración 3C) en detalle
1. Al terminar el análisis con competidores, el worker llama a `PlanService.generar_inicial` (`analizar_y_planificar` en `dependencias.py`): genera las promociones y la versión 1 del plan. `POST /planes` lo hace para análisis sin plan (cuentas anteriores a la 3C).
2. La IA devuelve JSON (`reglas_plan.leer_plan`, 1 reintento). Si se pidió «sin delivery» y el plan sigue con delivery, cuenta como respuesta inválida.
3. **RN-03 (ADR-020):** tope = mínimo(presupuesto, 20% del capital). Las acciones usan hasta el 85% (`acotar_costos` baja todo en proporción); el 15% queda para promociones. La inversión se calcula por reglas: monto = suma de acciones, reparto por `acciones.canal`, retorno ×2,3 a ×3,2.
4. **RN-04 (ADR-021):** 5 cambios (ajustes + regeneraciones) por plan y por día de Lima. Ajustar y regenerar responden 202; `planes.generando_desde` marca la generación y la web hace polling cada 1,5 s. Más de 60 s = `demorado`.
5. Aprobar publica `PlanAprobado`. Ajustar un plan aprobado lo vuelve a «borrador». Un análisis nuevo archiva el plan anterior.

### 7.6.1 Megaprompt y seguimiento (Iteración 4A) en detalle
1. **Megaprompt (ADR-022):** `reglas_megaprompt.construir` arma las 8 secciones con una plantilla y los datos guardados; no llama a la IA. `sanitizar` borra correos y teléfonos (RN-06). Solo para planes aprobados (409).
2. `POST /planes/{id}/megaprompt?vista_previa=true` responde 200 sin guardar. Sin el parámetro, guarda en `exportaciones` y publica `MegapromptExportado` (A-05). `GET /megaprompts` da el historial (HU-018).
3. **Seguimiento:** `negocio-worker` (grupo `negocio`) consume `PlanAprobado` y guarda la meta y la inversión por semana (`metas_plan`, `metas_semana`), con idempotencia en `eventos_procesados`. Espera a que `negocio` responda `/health`, así la migración corre antes.
4. `GET /negocio/seguimiento` da la serie real contra la meta (404 `SEG-SIN-PLAN` sin plan aprobado). `POST /negocio/ventas` registra un pedido. Desde la semana 3, con avance < 70%, sugiere reforzar.
5. Telemetría: A-16 es la mediana del último avance de cada negocio (informativa) y el embudo suma «Megaprompt exportado».

### 7.7 Puertos y servicios del compose
| Servicio | Puerto |
|---|---|
| `postgres` | 5432 |
| `redis` | 6379 |
| `identidad` | 8001 |
| `negocio` | 8002 |
| `inteligencia` | 8003 |
| `inteligencia-worker` | — |
| `telemetria` | 8006 |
| `telemetria-worker` | — |
| `gateway` | 8000 |
| `web` | 3000 |

La web llama a `/api/v1/*` y el gateway lo reenvía al servicio **sin el prefijo**.

---

## 8. Receta: cómo se construye una iteración
Este es el orden que funcionó en la 3A y la 3B:

1. **Leer** las HU de la iteración y sus 3 Gherkin en `docs/02_BACKLOG_HU.md` (fuente: `docs/_fuente/datos_backlog.py`), las RN de `05_VALOR…`, las tablas del esquema en `docs/modelo_datos/esquema_v1.sql` y las pantallas de referencia.
2. **Contrato:** revisar los endpoints en `contracts/_fuente/generar_contratos.py`. Si hace falta un campo o endpoint, se agrega ahí y se corre `python generar_contratos.py`.
3. **Servicio nuevo:** copiar la estructura de `services/negocio` o `services/inteligencia`.
   - Ajustar el Dockerfile (puerto), `pyproject.toml`, `migrations/env.py` (`ESQUEMA = "<servicio>"`) y `config.py` (usuario de BD `<servicio>_app`).
   - El rol y el esquema ya existen: los crea `infra/postgres/init`.
4. **Migración:** SQL tomado de `esquema_v1.sql`, en `op.execute(UP)` y `DOWN`. **Probar subir → bajar → subir con el rol del servicio**, no con el superusuario.
   - El esquema lo crea el init. `env.py` solo lo crea si no existe, mirando `pg_namespace` (ver BUG-001).
   - Si cambian columnas, también se actualiza `esquema_v1.sql`, el ER (`generar_er.py` + `mmdc`) y las desnormalizaciones en `doc_1b.py`.
5. **Capa de servicios primero, con pruebas unitarias:** cada escenario Gherkin es una prueba (`test_hu0XX_escN_…`), con dobles en memoria en `tests/unit/dobles.py`. Meta: cobertura ≥ 75% (A-13).
6. **API, repositorio SQL y eventos.** Si hay consumidores: `app/consumidor.py` y otro servicio `*-worker` en el compose.
7. **Infra:**
   - agregar el servicio al `docker-compose.yml` y a los `depends_on` del gateway;
   - si es ruta de IA, agregarla a `RUTAS_IA` del gateway con su prueba en `test_rutas.py`;
   - agregarlo a la matriz de `scripts/windows/ci.yml`;
   - agregar su health al bucle de espera de `iniciar.ps1` y su `qa_iteracion_X.py` al paso 6.
8. **Web:**
   - una carpeta por pantalla en `src/app/`;
   - lógica pura en `src/lib/*.ts`, con pruebas en `tests/*.test.ts`;
   - componentes en `src/components/<módulo>/`;
   - agregar la ruta al `matcher` de `middleware.ts`.
   - Copiar textos, colores y estructura de la pantalla de referencia.
9. **QA automático** `scripts/qa_iteracion_X.py` (solo librería estándar; reutiliza `Cliente` de `qa_iteracion_2.py`). Un caso por Gherkin (`QA-0XX-N`), más IDOR, métricas y regresión.
10. **Documentos:**
    - en `datos_backlog.py`, `ESTADO` pasa las HU a «En QA»;
    - en `generar_docs.py`, actualizar «Iteración actual», «Pruebas», el reporte de avance y el próximo paso;
    - crear `docs/qa/QA_ITERACION_X.md` con cómo levantarlo, el checklist por HU, las notas de alcance y el resultado;
    - correr `python generar_docs.py`.
11. **`PUBLICAR_ITERACION_X.bat`:** se copia del anterior cambiando la rama y el mensaje del commit.
12. Copiar a la PC, esperar «listo», leer los logs, esperar «VISTO BUENO», pasar las HU a «Aprobada», publicar y verificar `publicar.log`.

---

## 9. Convenciones de código, datos y textos
- **Idioma:** el código de dominio va en español (`guardar_perfil`, `NegocioService`, `reglas.py`). Los textos de la UI van en español neutro, frases cortas, sin jerga.
- **Montos:** soles, `Decimal` con 2 decimales en el backend. Los mensajes de validación salen tal cual de los Gherkin, por ejemplo «Ingresa un monto válido en soles» o «El presupuesto no puede superar tu capital».
- **Errores de dominio:** `rumbo_common.errores`: `validacion([{campo, mensaje}])` 422, `conflicto(codigo, detalle)` 409, `no_encontrado` 404. Los códigos de negocio llevan prefijo: `ONB-…` (onboarding) y `ANL-…` (análisis).
- **Commits:** `feat(HU-0XX..0YY): descripción`, con las líneas de coautoría que pone `publicar.ps1`.
- **Finales de línea:** `.gitattributes` fuerza LF en `.sh`, `.py` y `Dockerfile`, y CRLF en `.bat` y `.ps1`. Los `.ps1` se guardan en UTF-8 con BOM.
- **Diseño:** colores en `apps/web/tailwind.config.ts`.

  | Nombre | Color |
  |---|---|
  | indigo | #2D2A6E |
  | terracota | #C2410C |
  | menta | #1F8A70 |
  | ámbar | #F5A524 |
  | rojo | #D93A3F |
  | crema | #F7F6F2 |
  | arena | #E4E2DA |

  Tipografía: Plus Jakarta Sans en títulos e Inter en el cuerpo. Guía completa en `design/ux-ui-v1/00_MAPA_PANTALLAS_Y_GUIA_ESTILO.md`.

---

## 10. Pendientes: qué falta y en qué orden
### 10.1 Iteración 4A · Megaprompt y ventas: **aprobada** (04/12/2026)
Detalle en `docs/qa/QA_ITERACION_4A.md` y §7.6.1. Publicada en `iteracion-4a` (commit `740e58a`).

### 10.1.1 Cambio de proveedor de IA (decidido el 04/12/2026)
- El PO no usará Vertex AI: no tiene créditos educativos, el crédito de US$300 no cubre la API de Gemini en AI Studio y la prueba de Google Cloud pide un prepago de PEN 100 que el PO rechazó.
- `svc-inteligencia` usará la **API de Gemini (AI Studio, nivel gratuito)**. La key está en la variable de entorno de usuario `GEMINI_API_KEY` de Windows. **Nunca se imprime, se escribe en el repo ni se sube a Git.**
- El radar sigue con el dataset semilla: el grounding con Google Maps no está en el nivel gratuito.
- Las pruebas y el QA siguen con `FakeAIProvider`.
- **Aprobado** con el VISTO BUENO del 05/12/2026 (rama `ajuste-gemini`). Prueba real 4/4 y regresión con fake sin cambios:
  - `ia_gemini.py` (`GeminiProvider`, solo librería estándar) y `core/proveedor_ia.py`, que elige el proveedor según `IA_PROVEEDOR` (`fake` o `gemini`). 14 pruebas nuevas (94 en svc-inteligencia).
  - La key se lee como `SecretStr`, viaja en la cabecera `x-goog-api-key` y se borra de los errores. El nombre del negocio se reemplaza por «(omitido)» antes de enviar el prompt (RN-06).
  - Compose: `GEMINI_API_KEY:` sin valor (Docker la toma del entorno del proceso). `INICIAR_RUMBO.bat` la quita del entorno; `INICIAR_RUMBO_GEMINI.bat` la lee de la variable de usuario sin mostrarla.
  - `publicar.ps1` cancela el commit si encuentra algo con forma de API key de Google.
  - ADR-007, ADR-013 (D-05) y ADR-014 (D-06) revisadas; guía `docs/guias/GEMINI_API.md`; RNF-09, RNF-20, A-10, costos y arquitectura actualizados.
- Alternativa para el radar real, después de la 4B: Foursquare Places (US$200 de crédito mensual sin tarjeta). Solo se adopta si devuelve al menos 5 reposterías de Lima Norte con calificación. OpenStreetMap se descartó: no tiene precios ni calificaciones.

### 10.2 Iteración 4B (21 SP): **aprobada** (05/12/2026), QA 19/19
- **svc-marketplace** (puerto 8004) + `marketplace-worker` (grupo `marketplace`, streams de identidad y negocio). Seed: 6 aliados ficticios (Estudio Lumen va unido a `aliado@rumbo.pe`) y un anuncio activo de Empaques Kraft Lima para «Lima Norte».
- **ADR-023:** el marketplace copia lo mínimo del negocio (`clientes`) desde `OnboardingCompletado`, crea el aliado desde `UsuarioRegistrado` (categoría «otros», distrito «Lima») y oculta al aliado desactivado con el evento nuevo `UsuarioEstadoCambiado` (lo publica svc-identidad).
- Solicitud: pendiente → respondida → aceptada (el emprendedor) → cerrada (el aliado, con monto; comisión RN-01 copiada al trabajo).
- Anuncios: borrador o en revisión; RN-02 (S/ 20 por semana, también `CHECK`); máximo 2 por pantalla, de la zona del negocio, de aliados distintos, rotando por impresiones; siempre «Patrocinado».
- Identidad: `GET /admin/usuarios` y `PATCH /admin/usuarios/{id}` (cierra sesiones; 409 con admins). El login de un bloqueado da 403 `AUTH-DIS`.
- Telemetría: A-07, A-08 y el paso «Aliado contratado».
- Web: `/aliados` (17 y 18, con «Mis solicitudes»), `/aliado` (20), `/aliado/solicitudes`, `/aliado/anuncios` (21), `/admin/usuarios` y `/admin/anuncios` (22); tarjeta patrocinada en el inicio.
- QA: `scripts/qa_iteracion_4b.py` (19 casos) y `docs/qa/QA_ITERACION_4B.md`. Publicación: `PUBLICAR_ITERACION_4B.bat` (rama `iteracion-4b`).
- Pendiente de la 4B para después: edición del perfil del aliado y «Mis servicios»; pasarela de pago real.

### 10.3 Iteración 5 (5 SP): **aprobada** (05/12/2026), QA 10/10
- **HU-026:** `EstadoError` (pantalla 25) en todas las pantallas con datos: mensaje para la persona, «Reintentar», «Volver al inicio» y código (`lib/errores.ts`). `app/error.tsx` atrapa errores no previstos; `not-found.tsx` es el 404. La pantalla 24 muestra el avance del onboarding.
- **HU-027:** `/configuracion` con pestañas Perfil, Mi negocio y Privacidad. `POST /negocio/reanalizar` regenera análisis y plan. Eliminación de cuenta según ADR-024: negocio da de baja lógica (con lápida para que un token aún vigente no recree el negocio) e inteligencia borra análisis, planes y megaprompts.
- QA: `scripts/qa_iteracion_5.py` (10 casos) y `docs/qa/QA_ITERACION_5.md`. Publicación: `PUBLICAR_ITERACION_5.bat` (rama `iteracion-5`), solo después del VISTO BUENO.
- Pendiente para después: cambiar correo o contraseña.

### 10.3.1 Pendiente de la Iteración 5 original
- **Fotos de productos:** hoy se pega un enlace; falta subir archivos con almacenamiento de objetos.
- **Fidelidad visual:** revisar las 26 pantallas, la landing completa y la auditoría OWASP.
- **Piloto SUS** con 5 a 10 emprendedores (`03_METRICAS…` §2): B-01 a B-06.

### 10.4 Iteración 6 y tareas técnicas
- **TT-06 · IA real:** reemplazada por la API de Gemini (§10.1.1). Ya no se usa `docs/guias/GCP_VERTEX_AI.md`. La capa de servicios no cambia.
- **Despliegue (aprobado el 05/12/2026):** web en https://rumbo-ia-seven.vercel.app; gateway en https://rumbo-gateway-8th6.onrender.com. ADR-025 y guía paso a paso en `docs/guias/DESPLIEGUE_NUBE.md`. `render.yaml` crea los 6 servicios en Render Free desde `develop`. `scripts/nube.py` (con `PREPARAR_NUBE`, `CONFIGURAR_RENDER`, `ESTADO_NUBE`, `DESPERTAR_NUBE` y `QA_NUBE`) prepara Neon y Upstash y carga los secretos por la API de Render.
- **Sin workers gratis en Render:** los consumidores de eventos corren en un hilo dentro de cada API (`CONSUMIDOR_EN_PROCESO=true`). En local se siguen usando los contenedores `*-worker`.
- **Secretos de la nube:** solo en variables de usuario de Windows (`NEON_DATABASE_URL`, `UPSTASH_REDIS_URL`, `RENDER_API_KEY`, `GEMINI_API_KEY`, `RUMBO_NUBE_*`) y en Render. Las contraseñas de BD de la nube son aleatorias; los valores por defecto `negocio_app` e `inteligencia_app` quedan solo para local.

### 10.5 Pendientes de proceso
- [ ] **Mezclar el PR #1 (`integracion-develop` → `develop`).** Incluye de la 2 a la 5. `develop` tenía otra raíz (un solo commit de documentos), por eso la rama agrega un merge `-s ours` con contenido idéntico a `iteracion-5`. Lo mezcla el PO en GitHub cuando el CI esté en verde. Hay que hacerlo antes de la entrega final.
- [x] Primer CI en GitHub (PR #1, rama `integracion-develop`): falló solo identidad por BUG-005 (IP no válida → 500 en login). Corregido. Antes: En la 3C se ignoró B008 en `ci.yml` y se corrigieron los B904 del gateway; identidad y negocio no se pudieron pasar por el lint.
- [ ] Los logs de QA se ven con caracteres raros en Windows por el `Tee-Object` de PowerShell. Es solo visual; el contenido está bien.
- [ ] Presentación final (próxima semana): con todo completo, actualizar el prompt de `docs/presentacion/` y el prototipo, o mostrar el sistema real.

---

## 11. Bugs, problemas resueltos y lecciones
| Problema | Causa | Solución |
|---|---|---|
| BUG-001 · 503 al registrarse | `CREATE SCHEMA IF NOT EXISTS` exige permiso CREATE sobre la BD aunque el esquema ya exista | `migrations/env.py` mira `pg_namespace` y solo crea el esquema si falta |
| BUG-002 · el QA se caía en Windows | La consola usa cp1252 y no soporta «→» | `sys.stdout.reconfigure(encoding="utf-8")` y `$env:PYTHONIOENCODING="utf-8"` |
| Aviso de seguridad de Next | CVE en 15.5.4 | Actualizado a 15.5.29 |
| «docker no se reconoce» | Docker no estaba instalado | `INSTALAR_DOCKER.bat` |
| «Virtualization is disabled in firmware» | BIOS | Activar SVM o VT-x |
| JWT inválido en las pruebas | El reloj de prueba en el futuro rompía `iat` | Usar la hora real |
| No se podía escribir `.github/` desde Claude | Ruta protegida | `iniciar.ps1` copia `scripts/windows/ci.yml` |
| `.bat` con doble CR | Fin de línea | `.gitattributes` y archivos escritos con CRLF explícito |
| Se subió la carpeta `Claude outputs/` | La app de Claude la crea en la carpeta conectada | Está en `.gitignore` y `publicar.ps1` la saca del índice |
| La pantalla 08 daba 404 justo después de «Generar mi plan» | El worker tarda en crear el análisis (evento asíncrono) | La pantalla reintenta hasta 15 s antes de volver al inicio |
| En la etapa 1 se veía «0 competidores» un instante | Se contaban antes de guardarlos | Los competidores se guardan al terminar la etapa 1 |
| BUG-003 · bucle de espera de `iniciar.ps1` | Usaba `$i` como contador y como respuesta de inteligencia | La respuesta ahora es `$ia` |
| Timeouts de Redis («ciclo_fallido») en los workers | Lectura del bus que se corta durante `XREADGROUP BLOCK` | Se reintentan solos; no afectan el QA. Vigilar si crecen |

**Lecciones:**
- Probar cada migración con el **rol del servicio**.
- Toda vista con dueño necesita su prueba de IDOR.
- Todo proceso largo va con 202, polling y etapas visibles (RNF-04 y Nielsen).
- El QA de punta a punta se corre siempre completo: la regresión es gratis.

---

## 12. Prompt para arrancar una sesión nueva de Claude
Copia esto al inicio de la sesión nueva, con la carpeta `TRABAJOFINALRAMOS` conectada:

```text
Soy Giancarlo Aguirre, Product Owner del proyecto Rumbo (curso Desarrollo Adaptativo e Integrado, UNI).
Lee primero GUIA_CONTINUIDAD_PROYECTO.md en la raíz de la carpeta TRABAJOFINALRAMOS y luego docs/04_ESTADO_PROYECTO.md.
Trabajamos con el protocolo de la sección 3 de esa guía:
- construyes por etapas y copias los archivos a mi carpeta;
- yo corro INICIAR_RUMBO.bat y te escribo «listo»;
- tú lees los logs y corriges;
- yo reviso la web y doy «VISTO BUENO»;
- tú marcas las HU como aprobadas y preparas PUBLICAR_ITERACION_X.bat;
- yo lo ejecuto y te escribo «listo».
Respeta las reglas de la sección 4 (nada de secretos en git, nada en main, no me pidas contraseñas).
Responde en español neutro, con frases cortas y datos concretos, y dame una sola recomendación cuando te pida decidir.
Tarea de hoy: <por ejemplo, «empieza la Iteración 5» o «prepara el PR de iteracion-4b a develop»>.
```

---

## 13. Guía rápida para César y Ernesto
1. **Clonar y ubicarse en la última rama:**
   ```powershell
   git clone https://github.com/Kygarde/RumboIA.git
   cd RumboIA
   git checkout iteracion-5
   ```
2. **Levantar:** doble clic en `INICIAR_RUMBO.bat`. La primera vez instala Docker con `INSTALAR_DOCKER.bat` y reinicia. Abre http://localhost:3000.
3. **Leer en este orden:**
   1. esta guía;
   2. `docs/02_BACKLOG_HU.md` (tus HU están en la columna «Responsable»);
   3. `docs/06_ARQUITECTURA.md`;
   4. `docs/qa/QA_ITERACION_5.md`.
4. **Para trabajar una HU:**
   1. crea una rama desde la última `iteracion-*` (`git checkout -b iteracion-6`);
   2. sigue la receta de la §8;
   3. corre las pruebas: `pytest services/<servicio>/tests/unit` y en `apps/web`, `npm test`;
   4. corre el QA con `INICIAR_RUMBO.bat`;
   5. abre un pull request. **Otro integrante revisa y aprueba** (DoD: nadie aprueba su propia HU).
5. **Si cambias el backlog o el estado:** edita `docs/_fuente/*.py` y corre `python docs/_fuente/generar_docs.py`. No edites los `docs/0X_*.md` a mano.
6. **Si cambias el contrato:** edita `contracts/_fuente/generar_contratos.py` y corre `python contracts/_fuente/generar_contratos.py`.
7. **Si tienes dudas sobre una regla de negocio:** la respuesta está en `05_VALOR_Y_MODELO_NEGOCIO.md` (RN-01 a RN-07) o en `01_ADR_DECISIONES.md`.

---

## 14. Material de la presentación de avance
Está en `docs/presentacion/`:

| Archivo | Para qué |
|---|---|
| `PROMPT_PRESENTACION_AVANCE.md` | Prompt para generar el PPT de 18 diapositivas. Responde cada observación del profesor e incluye guion por orador y guion de demo |
| `Rumbo_prototipo_avance.html` | Prototipo navegable sin Docker ni internet. Usa los datos reales que genera el sistema: 14 competidores, cuadrante Premium y 4P de 8/7/7/7. Flechas ← → para avanzar y **H** para ocultar la barra |
| `capturas/` | 15 capturas de las pantallas para el PPT |
| `plantilla_prototipo.html` | Fuente del prototipo. Los datos van en `__DATA__`; se regeneran con el dataset semilla |

---

## 15. Glosario
| Término | Significado |
|---|---|
| PO | Product Owner (Giancarlo). Aprueba cada iteración con «VISTO BUENO» |
| HU | Historia de Usuario, en formato INVEST con 3 escenarios Gherkin |
| SP | Story Points (esfuerzo) |
| RN | Regla de negocio: RN-01 comisión 10%, RN-02 anuncio S/ 20 por semana, RN-03 tope de 20% del capital, RN-04 5 generaciones al día, RN-05 patrocinado sin sesgo, RN-06 megaprompt sin datos personales, RN-07 gratis para el emprendedor |
| RNF | Requisito no funcional |
| ADR | Registro de decisión de arquitectura |
| A-xx / B-xx | KPI del código (A) y del piloto con usuarios (B) |
| IDOR | Acceder a datos de otro usuario cambiando un id. Aquí responde 404 |
| Snapshot | Copia de los datos del negocio que viaja en `OnboardingCompletado`, para que inteligencia no lea la BD de negocio |
| Dataset semilla | 30 reposterías ficticias que reemplazan a Google Maps hasta que exista GCP |
| Megaprompt | Exportación del plan aprobado en 8 secciones, para usarla en otra IA |
| DLQ | Cola de eventos fallidos (`rumbo.dlq`) |
