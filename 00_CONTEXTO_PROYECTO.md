# Contexto del proyecto (Sección 2 del megaprompt, completada)

> Fuente: respuestas del Product Owner (01/12/2026) y feedback del profesor en la exposición (transcripción).
> Los puntos marcados **[SUPUESTO · VALIDAR]** son propuestas de Claude que el Product Owner debe confirmar en la Iteración 1A.

| Campo | Valor |
|---|---|
| **Curso** | Desarrollo Adaptativo e Integrado — UNI, 2026-2. Equipo: Giancarlo Aguirre (PO), César Dionicio y Ernesto Salazar. |
| **Nombre del proyecto** | **Rumbo** — "Tu plan de marketing, listo en minutos". **[SUPUESTO · VALIDAR]** |
| **Problema** | Los microemprendedores (gran parte informales) no saben dónde se posicionan frente a su competencia, qué precio poner ni cuánto invertir en promoción. No tienen formación en marketing ni dinero para contratar asesoría. |
| **Propuesta de valor** | Plan estratégico de marketing **automatizado**: el emprendedor llena un onboarding corto. El sistema escanea la competencia cercana, analiza las 4P (producto, precio, plaza y promoción) y calcula su posicionamiento. Con eso genera un plan con acciones, promociones y cuánto invertir según su capital. El usuario lo valida en un ciclo «¿te parece? sí / ajustar». |
| **Alcance MVP** | Rubro repostería en Lima. Otros rubros quedan fuera del MVP (Won't). |
| **Tipo de app** | Aplicación web responsive, primero escritorio (el profesor sugirió trabajar en el computador). |
| **Roles** | **Emprendedor:** onboarding, ver radar, posicionamiento, 4P, plan, inversión y promociones; ajustar o aprobar el plan; contratar aliados; registrar ventas. **Aliado** (proveedor de servicios: fotografía, empaques, delivery, imprenta): publicar servicios, responder cotizaciones, comprar anuncios. **Administrador:** gestionar usuarios, aprobar anuncios, ver comisiones y telemetría. **[SUPUESTO · VALIDAR el rol Aliado]** |
| **Monetización** | **Comisión** sobre los servicios de aliados contratados desde la app y **anuncios** patrocinados de aliados dentro de la app. El porcentaje de comisión y la tarifa de anuncios están **pendientes de definir por el PO**. |
| **Fuera de alcance (según el profesor)** | La generación de reels y contenido para redes queda fuera: es el proyecto de otro grupo y no se integra. |
| **Identidad visual** | Propuesta en `design/ux-ui-v1/00_MAPA_PANTALLAS_Y_GUIA_ESTILO.md`. |
| **Rúbrica** | La del megaprompt: HU INVEST con Gherkin, RNF, Matriz de Métricas Dual, Trazabilidad, ADR y QA Gates. El profesor pidió además mostrar **ágil completo**: stakeholders, procesos de negocio, división de tareas e historias. |
| **GCP** | **Solo para la capa de IA** (generación del análisis, del plan y del megaprompt), con la capa gratuita y los créditos de estudiante. **Decidido por el PO (01/12/2026).** El resto del stack no va en GCP. |
| **Stack** | Libre. Antecedente: arquitectura de 4 capas, Neon (PostgreSQL), Render y API de Gemini. En la Iteración 1A se eligen con formato A/B/C el backend, la BD, el hosting, la búsqueda de competencia y el servicio concreto de IA dentro de GCP. |
| **Entorno** | Claude con acceso a la carpeta `TRABAJOFINALRAMOS` de la PC. |

## Feedback del profesor (resumen accionable)
1. Enfocarse en el **plan estratégico automatizado** y en el posicionamiento. Las sugerencias de publicidad quedan como un añadido.
2. Analizar las **4P** y ubicar al emprendedor (gama alta, media o baja) frente a la competencia.
3. Las recomendaciones deben incluir **montos**: cuánto invertir según el capital del emprendedor.
4. Recolectar los datos clave del emprendedor sin que el proceso sea tedioso.
5. Ciclo de validación: el sistema propone y el usuario acepta o pide ajustes.
6. Faltó mostrar ágil: **stakeholders, proceso de negocio principal, división de tareas, historias de usuario y métricas**.

## Cambio de alcance v1.1 (01/12/2026): exportar el plan como megaprompt
**Pedido del PO:** al final del flujo, el emprendedor exporta su plan estratégico aprobado como un **megaprompt** que sirve de insumo para otra IA (ChatGPT, Gemini, Claude o cualquier otra).

- **Valor:** esto conecta con lo que dijo el profesor: «de ahí salta la pelota al software» del otro equipo. Rumbo no genera contenido, pero entrega un insumo listo para que otra herramienta lo haga.
- **Disparador:** botón «Exportar megaprompt» en la pantalla `13_plan_estrategico`, que lleva a la pantalla nueva `26_exportar_plan_megaprompt`.
- **Salidas:** copiar al portapapeles y descargar `.md`. También queda un historial de exportaciones.
- **Plataforma:** la IA corre en GCP. El servicio concreto se elige en la Iteración 1A.

### Estructura del megaprompt exportado **(aprobada por el PO, 01/12/2026)**
1. `# ROL`: qué rol debe asumir la IA destino.
2. `# CONTEXTO DEL NEGOCIO`: rubro, distrito, antigüedad, canales y catálogo con precios y márgenes.
3. `# POSICIONAMIENTO`: cuadrante, competidores clave y lectura de la IA.
4. `# ANÁLISIS 4P`: puntaje y hallazgos por cada P.
5. `# PLAN APROBADO`: objetivo, estrategias y cronograma de 4 semanas.
6. `# PRESUPUESTO`: capital, monto a invertir y distribución por canal.
7. `# TAREA`: lo que el usuario eligió pedir (calendario de publicaciones, copys de anuncios, plan de acción detallado).
8. `# RESTRICCIONES Y FORMATO DE SALIDA`: tono, idioma, extensión y formato.

Por privacidad, el megaprompt no incluye nombre del titular, correo, teléfono ni dirección exacta.
