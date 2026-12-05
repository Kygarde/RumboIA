# Guía TT-06 · IA real con la Gemini API (Google AI Studio, nivel gratuito)

Revisada el 04/12/2026. Reemplaza a `GCP_VERTEX_AI.md`. Decisiones: ADR-007, ADR-013 y ADR-014 en `docs/01_ADR_DECISIONES.md`.

## 1. Qué usa Rumbo
- `svc-inteligencia` llama a la Gemini API con `GeminiProvider` (`services/inteligencia/app/adapters/ia_gemini.py`).
- Modelo por defecto: `gemini-3.5-flash-lite`. Se cambia con la variable `GEMINI_MODELO`.
- Nivel gratuito: sin tarjeta ni facturación. Costo: S/ 0.
- El radar usa siempre el dataset semilla («Datos de demostración»). El grounding con Google Maps no está en el nivel gratuito.
- Las pruebas unitarias y el QA usan `FakeAIProvider`. No gastan cuota.

## 2. Dónde vive la API key
- En la **variable de entorno de usuario** `GEMINI_API_KEY` de Windows. Ya está creada.
- **Nunca** va en: el repo, `.env`, `docker-compose.yml`, el chat, capturas de pantalla ni logs.
- Para comprobar que existe **sin mostrarla**, en PowerShell:
  ```powershell
  [bool][Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "User")
  ```
  Debe responder `True`.
- Cómo llega al contenedor: `INICIAR_RUMBO_GEMINI.bat` la lee y la copia solo al entorno de ese proceso. `docker compose` la pasa a `inteligencia` y a `inteligencia-worker` porque el compose declara `GEMINI_API_KEY:` sin valor.
- En el servicio se guarda como `SecretStr`: no aparece en logs ni en errores. `GeminiProvider` la envía en la cabecera `x-goog-api-key`, no en la URL.
- `publicar.ps1` cancela el commit si algún archivo contiene algo con forma de API key de Google.

## 3. Cómo se usa
| Quiero… | Hago |
|---|---|
| Correr el QA completo (IA fake) | Doble clic en `INICIAR_RUMBO.bat`. La key no entra a ningún contenedor |
| Probar la IA real | Doble clic en `INICIAR_RUMBO_GEMINI.bat`. Corre el QA 2 y `scripts/prueba_gemini.py` (1 análisis y 1 plan, unas 4 llamadas). Resultado en `logs/prueba_gemini.log` |
| Volver al modo QA | `INICIAR_RUMBO.bat` otra vez |

`logs/prueba_gemini.log` muestra la tabla `llamadas_ia` con el modelo, los tokens, la duración (A-10) y el error, si hubo. Ahí no hay datos del negocio.

## 4. Privacidad (RN-06)
- En el nivel gratuito, Google puede usar los prompts para mejorar sus productos. No hay que enviar información sensible ni personal.
- `GeminiProvider` reemplaza el nombre del negocio por «(omitido)» antes de enviar el prompt. Viajan el catálogo, los precios y la competencia ficticia.
- El piloto SUS se hace con negocios de demostración, no con datos reales de emprendedores.

## 5. Límites y errores
- Los límites son **por proyecto** (por minuto y por día). La cuota diaria se reinicia a la medianoche, hora del Pacífico. El uso se ve en Google AI Studio → Usage.
- `GeminiProvider` reintenta 2 veces los errores 429, 500 y 503. Si sigue fallando, el análisis queda «fallido» con «Reintentar» y la falla cuenta en A-12.

| Error en `llamadas_ia` | Causa | Qué hacer |
|---|---|---|
| `HTTP 400` o `HTTP 403` | Key inválida o revocada | Crea otra key en AI Studio y actualiza la variable de usuario |
| `HTTP 404` | El modelo no existe o cambió de nombre | Define `GEMINI_MODELO` con un modelo vigente del nivel gratuito |
| `HTTP 429` | Se agotó la cuota por minuto o por día | Espera, o prueba al día siguiente |
| `Falta GEMINI_API_KEY` | La variable de usuario no existe | Créala (punto 6) |

## 6. Crear o rotar la key
1. En Google AI Studio → API keys, crea una key nueva. Si la anterior se filtró, bórrala.
2. En Windows: Configuración → Sistema → Información → Configuración avanzada del sistema → Variables de entorno → **Variables de usuario** → `GEMINI_API_KEY`. Pega la key ahí, no en una terminal con historial.
3. Cierra y vuelve a abrir la ventana desde la que lanzas los `.bat`, y corre `INICIAR_RUMBO_GEMINI.bat`.
