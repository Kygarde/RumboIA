# Radar con Google Maps · Vertex AI (ADR-027)

Desde el 08/12/2026 el radar puede usar datos reales de Google Maps con Gemini en Vertex AI, pagados con el crédito de prueba de Google Cloud de un compañero del equipo (proyecto `rumbo-radar`). El resto de la IA (análisis, plan, megaprompt) sigue con la Gemini API gratuita de AI Studio (`docs/guias/GEMINI_API.md`): el crédito de US$ 300 no sirve para AI Studio.

## Costo
- Un escaneo del radar = 1 «grounded prompt» con Google Maps. Ampliar el radio hace otro.
- Precio público en Vertex: US$ 25 por 1000 grounded prompts (unos US$ 0,025 por análisis), más los tokens del modelo.
- Durante la prueba gratuita no hay cobros: si se acaba el crédito o pasan 90 días, el proyecto se detiene y el radar vuelve solo al dataset de demostración.

## 1. Cuenta de servicio (una vez, en Cloud Shell)
Abre https://console.cloud.google.com con tu cuenta, elige el proyecto `rumbo-radar` y pulsa el ícono **>_** (Activar Cloud Shell). Pega:

```
gcloud config set project rumbo-radar
gcloud services enable aiplatform.googleapis.com
gcloud iam service-accounts create rumbo-radar-sa --display-name="Rumbo radar"
gcloud projects add-iam-policy-binding rumbo-radar --member="serviceAccount:rumbo-radar-sa@rumbo-radar.iam.gserviceaccount.com" --role="roles/aiplatform.user" --condition=None
gcloud iam service-accounts keys create rumbo-radar-llave.json --iam-account=rumbo-radar-sa@rumbo-radar.iam.gserviceaccount.com
cloudshell download rumbo-radar-llave.json
```

**Espera** a que el navegador termine de descargar el archivo («Se transfirió 1 elemento») y recién entonces bórralo de Cloud Shell. Si pegas todo junto, el `rm` lo borra antes de la descarga (pasó el 08/12/2026):

```
rm rumbo-radar-llave.json
```

La cuenta de servicio solo tiene el rol **Vertex AI User**: no puede tocar facturación ni otros recursos.

## 2. Guardar la llave en tu PC
1. `GUARDAR_LLAVE_GCP.bat`: arrastra el archivo descargado a la ventana y pulsa Enter. Queda en tus variables de usuario `RUMBO_GCP_SA_JSON` (base64) y `RUMBO_GCP_PROYECTO`.
2. **Borra el archivo `.json`** y vacía la papelera. Nunca lo subas al repo ni lo mandes por chat (`.gitignore` y `PUBLICAR_*.bat` lo bloquean).
3. `PROBAR_RADAR.bat`: prueba los modelos de Vertex del más nuevo al más antiguo (los 404 no cuestan), hace 1 búsqueda real cerca de la Plaza San Martín y guarda el modelo que funcionó en `RUMBO_RADAR_MODELO`. `gemini-2.5-flash` ya no está disponible en Vertex (404 el 08/12/2026).

## 3. Llevarlo a la nube
`CONFIGURAR_RENDER.bat` carga en `rumbo-inteligencia` las variables `RADAR_FUENTE=maps`, `GCP_PROYECTO` y `GCP_SA_JSON`, y vuelve a desplegar. Luego `QA_NUBE.bat`.

## Comportamiento
- Con datos de Google Maps, el Radar muestra cada competidor con el enlace «Fuente: Google Maps» (atribución que exige Google) y sin la etiqueta «Datos de demostración».
- Maps da un nivel de precios ($ a $$$$), no soles: el precio se estima contra el precio promedio del negocio y la tarjeta lo aclara.
- Si Vertex falla (sin crédito, permisos, red), el análisis no se cae: usa el dataset semilla y vuelve la etiqueta «Datos de demostración».
- Para volver al dataset: borra `RUMBO_GCP_SA_JSON` y en Render pon `RADAR_FUENTE=semilla` en `rumbo-inteligencia`.

## Pendiente conocido
Los términos de Grounding with Google Maps solo permiten guardar los `placeId`. Rumbo guarda nombre, calificación y reseñas de cada competidor junto al análisis. Para la demo académica se acepta; para producción hay que guardar solo el `placeId` y volver a consultar el resto al mostrarlo.
