# Rumbo · Plan estratégico de marketing automatizado

> **¿Retomas el proyecto?** Empieza por [`GUIA_CONTINUIDAD_PROYECTO.md`](GUIA_CONTINUIDAD_PROYECTO.md).

Proyecto del curso **Desarrollo Adaptativo e Integrado** (UNI, 2026-2).

## Arrancar en local
```powershell
Copy-Item .env.example .env
pip install cryptography; python scripts/generar_llaves_jwt.py
docker compose -f infra/docker-compose.yml --env-file .env up --build
```
- Web: http://localhost:3000 (cuentas de prueba en `docs/qa/QA_ITERACION_2.md`).
- QA automático: `python scripts/qa_iteracion_2.py`, `qa_iteracion_3a.py`, `qa_iteracion_3b.py`, `qa_iteracion_3c.py` y `qa_iteracion_4a.py` (o doble clic en `INICIAR_RUMBO.bat`).

## Estructura del repositorio
```
TRABAJOFINALRAMOS/
├── apps/web/                          ← Next.js + TypeScript + Tailwind (tokens de la guía de estilo)
├── services/
│   ├── gateway/                       ← API Gateway (JWT, rate limit, CSRF, correlation-id)
│   ├── identidad/                     ← HU-001..004: usuarios, sesiones, RBAC
│   ├── negocio/                       ← HU-005..008 y HU-019: onboarding y seguimiento de ventas (API + worker)
│   ├── inteligencia/                  ← HU-009..018: análisis, plan estratégico y megaprompt (API + worker)
│   └── telemetria/                    ← HU-025: eventos, métricas A-01..A-16 (API + worker)
├── packages/rumbo_common/             ← eventos, bus Redis Streams, errores RFC 9457, JWT, logs
├── contracts/                         ← OpenAPI del gateway + JSON Schema de 19 eventos
├── infra/                             ← docker-compose.yml + init de Postgres (un rol y un esquema por servicio)
├── scripts/                           ← generar_llaves_jwt.py, qa_iteracion_2/3a/3b/3c/4a.py, windows/ (.ps1 y ci.yml)
├── docs/                              ← documentos vivos 01–08, qa/, guias/, arquitectura/, modelo_datos/
├── design/                            ← UX/UI v1 y delta v1.1 (prompts)
├── Rumbo_25_pantallas_ChatGPT/        ← 26 pantallas oficiales
└── .github/workflows/ci.yml           ← lint + pruebas + cobertura + build de la web
```

## Estado
| Iteración | Estado |
|---|---|
| 0 · UX/UI v1 | Aprobada |
| 0 · Delta v1.1 (megaprompt) | Aprobada |
| 1A · HU, RNF, métricas, stack | Aprobada |
| 1B · Arquitectura y modelo de datos | Aprobada |
| 2 · Base, autenticación y telemetría | Aprobada (QA 15/15) |
| 3A · Onboarding | Aprobada (QA 17/17) |
| 3B · Análisis de competencia | Aprobada (QA 17/17) |
| 3C · Plan estratégico | Aprobada (QA 16/16) |
| 4A · Megaprompt y ventas | Aprobada (VISTO BUENO 04/12/2026) |
| 4B · Marketplace y anuncios | Aprobada (VISTO BUENO 05/12/2026) |
| 5 · Calidad y cierre | Aprobada (VISTO BUENO 05/12/2026) |
| 6 · Despliegue en la nube | Aprobada (VISTO BUENO 05/12/2026) · https://rumbo-ia-seven.vercel.app |

## Regenerar los paquetes de prompts
```bash
cd design/ux-ui-v1/fuente
python generar_zips_uxui.py
```

## Nube
Google solo para la capa de IA: Gemini API de AI Studio en nivel gratuito (ADR-007, ADR-013). La key va en la variable de entorno `GEMINI_API_KEY`, nunca en el repo. `INICIAR_RUMBO.bat` usa `FakeAIProvider` y corre el QA; `INICIAR_RUMBO_GEMINI.bat` usa la IA real (guía en `docs/guias/GEMINI_API.md`). El radar usa un dataset semilla de demostración.
