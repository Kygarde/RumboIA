# QA · Iteración 2: Base, autenticación y telemetría

Rama: `iteracion-2` · Responsable de QA: Giancarlo Aguirre (PO) · Fecha de entrega: 01/12/2026

## 1. Kit de arranque y pruebas locales

### Requisitos (una sola vez)
- **Docker Desktop** (Windows) en ejecución.
- **Python 3.12+** con `pip install cryptography`. Solo hace falta para generar las llaves.
- Puertos libres: 3000 (web), 8000 (gateway), 8001 (identidad), 8006 (telemetría), 5432 (Postgres) y 6379 (Redis).

### Levantar todo (desde la raíz del repo)
```powershell
Copy-Item .env.example .env                 # en Git Bash: cp .env.example .env
python scripts/generar_llaves_jwt.py        # llaves JWT RS256 + contraseñas de BD aleatorias en .env
docker compose -f infra/docker-compose.yml --env-file .env up --build
```
Las migraciones (Alembic) y el seed se ejecutan solos al arrancar `identidad` y `telemetria`. La primera vez tarda unos minutos porque se construyen las imágenes.

| Qué | URL |
|---|---|
| Web | http://localhost:3000 |
| API Gateway | http://localhost:8000/health |
| Documentación de identidad (Swagger) | http://localhost:8001/docs |
| Documentación de telemetría | http://localhost:8006/docs |

### Credenciales de prueba (seed determinista)
| Rol | Correo | Contraseña | Entra a |
|---|---|---|---|
| Emprendedor | `emprendedor@rumbo.pe` | `Rumbo2026!` (o tu `SEED_PASSWORD`) | `/inicio` |
| Aliado | `aliado@rumbo.pe` | `Rumbo2026!` | `/aliado` |
| Admin | `admin@rumbo.pe` | `Rumbo2026!` | `/admin` |

### Pruebas automáticas
```powershell
# QA de punta a punta contra el entorno levantado (solo librería estándar):
python scripts/qa_iteracion_2.py

# Pruebas unitarias sin Docker (en un entorno virtual):
python -m venv .venv; .venv\Scripts\activate
pip install -e "packages/rumbo_common[fastapi,test]" -e "services/identidad[test]" -e "services/telemetria[test]" -e "services/gateway[test]"
pytest packages/rumbo_common/tests
cd services/identidad; pytest tests/unit; cd ../..
```

### Ver los datos en la BD
```powershell
docker compose -f infra/docker-compose.yml exec postgres psql -U postgres -d rumbo -c "select email, rol, estado from identidad.usuarios"
docker compose -f infra/docker-compose.yml exec postgres psql -U postgres -d rumbo -c "select tipo, count(*) from telemetria.eventos group by 1"
```

### Reiniciar desde cero
```powershell
docker compose -f infra/docker-compose.yml down -v      # -v borra los datos de la BD local (solo tu entorno de pruebas)
```

## 2. Checklist de QA por Historia de Usuario

### HU-001 · Registro con rol
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-001-1 | En `/registro` elige «Soy emprendedor», escribe nombre, un correo nuevo y `clave1234`, acepta los términos y pulsa «Crear cuenta» | Entras a `/inicio` con «Hola, <nombre>» y el estado vacío «Aún no tienes un plan». En BD hay una fila en `identidad.usuarios` y un evento `UsuarioRegistrado` en `telemetria.eventos` |
| QA-001-2 | Repite con el mismo correo en MAYÚSCULAS | Debajo del correo aparece «Este correo ya está registrado» y no se crea otra fila |
| QA-001-3 | Escribe la contraseña `abc` | Las reglas «Al menos 8 caracteres» y «Al menos un número» quedan en gris y el botón sigue deshabilitado |

> **Nota:** el Gherkin dice «entro al paso 1 del onboarding». El onboarding se construye en la 3A; por ahora el registro lleva al inicio con el estado vacío (pantalla 24).

### HU-002 · Inicio de sesión
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-002-1 | Entra con cada cuenta de la tabla de credenciales | Cada rol llega a su panel: `/inicio`, `/aliado` o `/admin`. En DevTools → Application → Cookies, `rumbo_session` es HttpOnly |
| QA-002-2 | Entra con una contraseña incorrecta y luego con un correo que no existe | Ambos casos muestran exactamente «Correo o contraseña incorrectos» |
| QA-002-3 | Equivócate 5 veces seguidas con una cuenta nueva y luego pon la contraseña correcta | «Demasiados intentos fallidos. Intenta de nuevo en 15 minutos.» En telemetría queda un `LoginFallido` con `bloqueo_aplicado: true` |

> Para desbloquear sin esperar 15 min (solo en local): `update identidad.usuarios set bloqueado_hasta=null where email='...'; delete from identidad.intentos_login where email='...';`

### HU-003 · Control de acceso por rol
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-003-1 | Como emprendedor, abre DevTools → Network y recarga `/inicio` | `GET /api/v1/auth/me` devuelve solo tus datos |
| QA-003-2 | Recurso ajeno por URL | **Se verifica en la 3A**, que trae el primer recurso con dueño (el negocio). La regla anti-IDOR (404) ya está implementada y probada en `rumbo_common` |
| QA-003-3 | Entra como aliado y escribe `http://localhost:3000/admin` | Te devuelve a `/aliado`. En la consola: `fetch('/api/v1/admin/metricas').then(r=>r.status)` da `403` |

### HU-004 · Cerrar sesión
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-004-1 | Pulsa el avatar (arriba a la derecha) y luego «Cerrar sesión» | Vuelves a `/login` con «Cerraste sesión correctamente» |
| QA-004-2 | Ejecuta `python scripts/qa_iteracion_2.py` | El caso QA-004-2 pasa: reutilizar la cookie de una sesión cerrada da 401 |
| QA-004-3 | Sesión expirada (24 h) | Lo cubre una prueba automática (`test_token_expirado_da_mensaje_de_sesion_expirada`). Si la cookie expira, la web lleva a `/login` con «Tu sesión expiró» |

### HU-025 · Panel de métricas (base)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-025-1 | Haz algunos registros y logins y luego entra como admin | Las tarjetas A-09 (latencia p95) y A-11 (errores 5xx) muestran valores. El embudo cuenta en «Registro» a los emprendedores nuevos |
| QA-025-2 | Pulsa «Exportar CSV» | Se descarga `metricas_<desde>_<hasta>.csv` con las columnas `id,nombre,valor,meta,cumple` |
| QA-025-3 | Ejecuta `down -v`, vuelve a levantar y entra como admin | Las métricas de producto muestran «Sin datos aún», sin errores |

## 3. Pruebas automatizadas ejecutadas por Claude antes de entregar
| Componente | Pruebas | Resultado | Cobertura de la lógica |
|---|---|---|---|
| `rumbo_common` (JWT, eventos, bus, errores) | 14 | 14 de 14 pasan | — |
| svc-identidad (dominio, HU-001/002/004/027) | 14 | 14 de 14 pasan | 92% |
| svc-telemetria (métricas, HU-025) | 5 | 5 de 5 pasan | 97% |
| api-gateway (rutas, CSRF, rate limit) | 6 | 6 de 6 pasan | 95% |
| Migraciones SQL en PostgreSQL 16 | upgrade → downgrade → upgrade de identidad y telemetría; seed idempotente; aislamiento entre esquemas | OK | — |

**No se pudo ejecutar en este entorno** (no tiene FastAPI, SQLAlchemy ni Node instalados y las instalaciones están bloqueadas):
- las pruebas de integración API + BD (`services/identidad/tests/integration`);
- el `docker compose` completo;
- el build y las pruebas de la web.

Corren en tu PC con el kit de arriba y en el CI de GitHub (`.github/workflows/ci.yml`) al hacer push.

## 4. Resultado del QA del PO (01/12/2026)
- `scripts/qa_iteracion_2.py` en la PC del PO con Docker: **15 de 15 casos pasan**. A-09 = 234 ms; A-11 = 0%.
- Validación visual y funcional del PO: **VISTO BUENO**.
- Bugs corregidos durante el QA:
  - **BUG-001:** la migración usaba `CREATE SCHEMA IF NOT EXISTS`, que exige permiso CREATE sobre toda la BD, y el servicio daba 503. Ahora verifica primero si el esquema existe.
  - **BUG-002:** el script de QA no imprimía en la consola de Windows (cp1252). Se forzó UTF-8.
  - **Seguridad:** Next.js pasó de 15.5.4 a 15.5.29.
