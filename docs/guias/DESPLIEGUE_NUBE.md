# Despliegue de Rumbo en la nube (Iteración 6 · ADR-025)

Costo: S/ 0. Ningún paso pide tarjeta. Si alguna página la pide, detente y avisa.

| Pieza | Servicio | Plan |
|---|---|---|
| Web (Next.js) | Vercel | Hobby |
| 6 APIs (gateway, identidad, negocio, inteligencia, marketplace, telemetría) | Render | Free, región Virginia |
| PostgreSQL | Neon | Free, AWS US East 1 |
| Redis Streams (bus de eventos) | Upstash | Free, us-east-1 |
| IA | Gemini API (AI Studio) | Nivel gratuito |

## Reglas de seguridad
- Los secretos van **solo** en variables de entorno de usuario de Windows y dentro de Render. Nunca en el repo, en un log ni en el chat.
- El repo es público. `PUBLICAR_*.bat` cancela el commit si encuentra una API key, una URL con clave de Neon o Upstash, una clave de Render o una llave privada.
- Las cuentas de demo de la nube **no** usan `Rumbo2026!`. Su contraseña está en la variable de usuario `RUMBO_NUBE_SEED_PASSWORD` (se crea en el paso 2).

Para crear una variable de usuario: *Inicio → «Editar las variables de entorno de esta cuenta» → Nueva*. Después cierra y vuelve a abrir las ventanas de comandos.

## 1. Cuentas y variables (una sola vez)
| Variable de usuario | De dónde sale |
|---|---|
| `NEON_DATABASE_URL` | Neon → proyecto `rumbo` → *Connect* → cadena **directa** (el host no debe tener `-pooler`) |
| `UPSTASH_REDIS_URL` | Upstash → base `rumbo` → la URL que empieza con `rediss://` |
| `RENDER_API_KEY` | Render → *Account Settings → API Keys → Create API Key* |
| `GEMINI_API_KEY` | Ya existe (Iteración 4A) |

## 2. `PREPARAR_NUBE.bat`
Hace tres cosas y deja el detalle en `logs/nube_preparar.log`:
1. Crea una sola vez las llaves JWT y las contraseñas de la nube como variables de usuario `RUMBO_NUBE_*`.
2. En Neon crea un rol y un esquema por servicio (como en local) y prueba cada rol.
3. Prueba Upstash (`PONG`).

Puedes repetirlo sin riesgo: no cambia lo que ya existe.

## 3. Blueprint en Render
1. Render → *New → Blueprint*. Elige el repo `Kygarde/RumboIA` y la rama **`develop`**.
2. Render lee `render.yaml` y muestra los 6 servicios `rumbo-*` en plan *Free*. Ponle de nombre `rumbo` y pulsa *Deploy Blueprint*.
3. El primer despliegue **falla**: todavía no tiene la base de datos ni Redis. Es normal.

## 4. `CONFIGURAR_RENDER.bat`
Carga por la API de Render los secretos de cada servicio y las URLs de los servicios en el gateway. Después vuelve a desplegar los 6.
Al final muestra la **URL del gateway** (no es secreta). Anótala.

Ejecuta `ESTADO_NUBE.bat` cada 2 o 3 minutos hasta que los 6 digan `live` (de 5 a 10 minutos).

## 5. Web en Vercel
1. Vercel → *Add New → Project* → importa `Kygarde/RumboIA`.
2. *Root Directory*: `apps/web`. *Framework*: Next.js.
3. *Environment Variables*: `GATEWAY_URL` = la URL del gateway del paso 4 (sin `/` al final).
4. *Deploy*.
5. *Settings → Environments → Production → Branch Tracking*: cambia la rama a **`develop`** y vuelve a desplegar. La rama por defecto del repo es otra.
6. Crea la variable de usuario `RUMBO_WEB_URL` con la dirección `https://….vercel.app` del proyecto.

## 6. `QA_NUBE.bat`
Despierta los servicios y corre el QA de las iteraciones 2 y 5 a través de Vercel, con la IA real (Gemini). Log en `logs/nube_qa.log`.

## 7. Borde y límites (ADR-026)
Hazlo en este orden para no cortar la web:
1. `COPIAR_SECRETO_VERCEL.bat`: copia el secreto sin mostrarlo. En Vercel: *Settings → Environment Variables → Add*, `RUMBO_SECRETO_BORDE` = Ctrl+V, en los tres entornos. Luego *Deployments → ⋯ → Redeploy*.
2. `CONFIGURAR_RENDER.bat`: carga el mismo secreto en los 6 servicios y los vuelve a desplegar.
3. `QA_NUBE.bat`: además del QA 2 y 5, comprueba que el gateway y los servicios rechazan llamadas directas (QA-SEG).

Desde aquí, solo la web de Vercel puede usar Rumbo. Límites: 10 cuentas nuevas por IP por hora, 3 análisis con IA por usuario por día y 60 solicitudes por minuto.

## 8. Radar con Google Maps (opcional, ADR-027)
Sigue `docs/guias/GCP_VERTEX_AI.md`: cuenta de servicio en Cloud Shell, `GUARDAR_LLAVE_GCP.bat`, `PROBAR_RADAR.bat` y `CONFIGURAR_RENDER.bat`.

## Antes de cada demo
1. Abre la página de inicio de sesión 1 o 2 minutos antes: despierta los servicios sola y avisa con «Preparando Rumbo…». `DESPERTAR_NUBE.bat` sigue sirviendo. Render Free duerme cada servicio tras 15 minutos sin tráfico y tarda hasta 1 minuto en despertarlo.
2. Entra con `emprendedor@rumbo.pe`, `aliado@rumbo.pe` o `admin@rumbo.pe` y la contraseña de `RUMBO_NUBE_SEED_PASSWORD`.

## Límites del plan gratuito
- Render: 750 horas al mes para todos los servicios juntos; solo cuentan mientras están despiertos.
- Neon: 100 horas de cómputo al mes y 1 GB. Se duerme a los 5 minutos sin uso.
- Upstash: 500 000 comandos al mes. Cada servicio despierto usa unos 240 por hora esperando eventos.
- Gemini: límites por minuto y por día del nivel gratuito. Si se exceden, la pantalla muestra el error con su código.

## Si algo falla
| Síntoma | Qué hacer |
|---|---|
| `PREPARAR_NUBE` dice que falta una variable | Créala (paso 1), cierra la ventana y vuelve a ejecutar |
| `CONFIGURAR_RENDER` dice que no encuentra `rumbo-…` | Falta el Blueprint (paso 3) o tiene otro nombre |
| Un servicio queda en `build_failed` o `update_failed` | Render → servicio → *Logs*. Copia aquí solo el error, nunca variables |
| La web responde 500 al iniciar sesión | `DESPERTAR_NUBE.bat` y reintenta en 1 minuto |
| El análisis no avanza | El servicio de inteligencia estaba dormido: espera 1 minuto; el evento se procesa al despertar |
