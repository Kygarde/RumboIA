# Guía TT-06 · Preparar Vertex AI en GCP (lo hace el PO; Claude no tiene acceso a tu consola)

Objetivo: que `svc-inteligencia` (Iteración 3B) llame a Gemini con una **cuenta de servicio**, consumiendo los créditos de estudiante (ADR-007, ADR-012).

1. **Proyecto:** en console.cloud.google.com crea el proyecto `rumbo-uni` y vincúlalo a la cuenta de facturación de tus créditos de estudiante. Si te pide tarjeta, estás en la prueba gratuita y no en los créditos educativos.
2. **API:** en «APIs y servicios», habilita **Vertex AI API**.
3. **Cuenta de servicio:** en «IAM → Cuentas de servicio», crea `rumbo-inteligencia` con el rol **Vertex AI User** (`roles/aiplatform.user`). No le des Owner ni Editor.
4. **Llave:** en la cuenta de servicio, entra a «Claves → Agregar clave → JSON» y descarga el archivo.
   - Guárdalo **fuera del repo**, por ejemplo en `C:\Users\<tú>\secretos\rumbo-gcp.json`.
   - En la 3B se pasará como `GOOGLE_APPLICATION_CREDENTIALS`. Nunca va en Git.
5. **Presupuesto:** en «Facturación → Presupuestos y alertas», crea una alerta de USD 5 para enterarte antes de gastar los créditos (RNF-20).
6. **Región:** usaremos `us-central1`. Anota el ID del proyecto.

Cuando esté listo, pásame solo el **ID del proyecto** (no la llave). Las pruebas automáticas no gastan créditos: usan `FakeAIProvider` con respuestas grabadas.
