# Rumbo · Plan estratégico de marketing automatizado

Proyecto del curso **Desarrollo Adaptativo e Integrado** (UNI, 2026-2).

## Arrancar en local
```powershell
Copy-Item .env.example .env
pip install cryptography; python scripts/generar_llaves_jwt.py
docker compose -f infra/docker-compose.yml --env-file .env up --build
```
- Web: http://localhost:3000 (cuentas de prueba en `docs/qa/QA_ITERACION_2.md`).
- QA automático: `python scripts/qa_iteracion_2.py`.

## Estructura del repositorio
```
TRABAJOFINALRAMOS/
├── apps/web/                          ← Next.js + TypeScript + Tailwind (tokens de la guía de estilo)
├── services/
│   ├── gateway/                       ← API Gateway (JWT, rate limit, CSRF, correlation-id)
│   ├── identidad/                     ← HU-001..004: usuarios, sesiones, RBAC
│   └── telemetria/                    ← HU-025: eventos, métricas A-01..A-16 (API + worker)
├── packages/rumbo_common/             ← eventos, bus Redis Streams, errores RFC 9457, JWT, logs
├── contracts/                         ← OpenAPI del gateway + JSON Schema de 19 eventos
├── infra/                             ← docker-compose.yml + init de Postgres (un rol y un esquema por servicio)
├── scripts/                           ← generar_llaves_jwt.py, qa_iteracion_2.py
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
| 3A · Onboarding | Siguiente |

## Regenerar los paquetes de prompts
```bash
cd design/ux-ui-v1/fuente
python generar_zips_uxui.py
```

## Nube
GCP solo para la capa de IA (capa gratuita y créditos de estudiante). El servicio concreto se define en la Iteración 1A.
