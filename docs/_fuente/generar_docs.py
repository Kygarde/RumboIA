# -*- coding: utf-8 -*-
"""Genera los documentos vivos de /docs a partir de datos_backlog.py.
Uso: python generar_docs.py   (escribe en ../)"""
import os
from collections import OrderedDict
from datos_backlog import EPICAS, ESTADO, HU, HU_FUERA
import decisiones
import doc_1b

DOCS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FECHA = "05/12/2026"
FECHA_ADR = "01/12/2026"   # fecha de las decisiones de 0 a 3B (no cambia al actualizar los documentos)

def w(nombre, txt):
    with open(os.path.join(DOCS, nombre), "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")

# =====================================================================
# 02_BACKLOG_HU.md
# =====================================================================
def backlog():
    total = sum(h["sp"] for h in HU)
    por_it = OrderedDict()
    for h in HU:
        por_it.setdefault(h["it"], []).append(h)
    orden_it = ["2", "3A", "3B", "3C", "4A", "4B", "5"]
    resumen_it = "\n".join(
        f"| {it} | {', '.join(h['id'] for h in por_it.get(it, []))} | {sum(h['sp'] for h in por_it.get(it, []))} |"
        for it in orden_it)
    por_m = {}
    for h in HU:
        por_m.setdefault(h["moscow"], [0, 0]); por_m[h["moscow"]][0] += 1; por_m[h["moscow"]][1] += h["sp"]
    resumen_m = " · ".join(f"**{k}:** {v[0]} HU / {v[1]} SP" for k, v in sorted(por_m.items(), key=lambda x: ["Must","Should","Could","Won't"].index(x[0])))
    por_resp = {}
    for h in HU:
        por_resp.setdefault(h["resp"], [[], 0]); por_resp[h["resp"]][0].append(h["id"]); por_resp[h["resp"]][1] += h["sp"]

    tabla = "\n".join(f"| {h['id']} | {h['ep']} | Como {h['rol']}, quiero {h['accion']} | {h['moscow']} | {h['sp']} | {h['it']} | {h['resp']} | {ESTADO.get(h['id'], 'Pendiente')} |" for h in HU)

    detalle = []
    for ep, nombre in EPICAS.items():
        detalle.append(f"\n### {ep} · {nombre}\n")
        for h in [x for x in HU if x["ep"] == ep]:
            esc = []
            for i, (t, d, c, e) in enumerate(h["g"], 1):
                esc.append(f"  Escenario {i}: {t}\n    Dado {d}\n    Cuando {c}\n    Entonces {e}")
            detalle.append(f"""#### {ep} / {h['id']}
**Narrativa:** Como **{h['rol']}**, quiero **{h['accion']}**, para **{h['beneficio']}**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| {h['moscow']} | {h['sp']} | {h['it']} | {h['resp']} | {', '.join('`'+p+'`' for p in h['pantallas'])} | {', '.join(h['metricas']) or '—'} | {ESTADO.get(h['id'], 'Pendiente')} |

```gherkin
Característica: {h['accion'][0].upper() + h['accion'][1:]}
{chr(10).join(esc)}
```
""")
    fuera = "\n".join(f"| {a} | Won't (MVP) | {b} |" for a, b in HU_FUERA)
    resp = "\n".join(f"| {k} | {', '.join(v[0])} | {v[1]} |" for k, v in sorted(por_resp.items()))

    return f"""
# 02 · Backlog de Historias de Usuario y RNF

Proyecto **Rumbo** · Iteración 1A · Actualizado: {FECHA} · Estado: **pendiente de VISTO BUENO**

## 1. Stakeholders
| Stakeholder | Tipo | Interés principal | Influencia | Cómo participa |
|---|---|---|---|---|
| Emprendedor de repostería (microempresa, a menudo informal) | Usuario principal | Vender más con poco capital y sin saber marketing | Alta | Onboarding, plan, validación «¿te parece?», piloto SUS |
| Aliado / proveedor de servicios (fotografía, empaques, delivery, imprenta) | Usuario y cliente pagador | Conseguir clientes nuevos | Media | Marketplace, cotizaciones, anuncios |
| Administrador de Rumbo (equipo) | Usuario interno | Calidad, ingresos y métricas | Alta | Aprobación de anuncios, panel de métricas |
| Profesor del curso | Evaluador / sponsor académico | Valor de negocio, aplicación de ágil, métricas | Muy alta | Revisión de entregables y exposición |
| Equipo de generación de contenido (otro grupo del curso) | Consumidor del megaprompt | Recibir un insumo estructurado para crear contenido | Media | Usa el megaprompt exportado (EP-05) |
| Clientes finales del emprendedor | Indirecto | Mejores productos, promociones y canales | Baja | Su comportamiento se refleja en las reseñas y las ventas |
| Google (Gemini API en AI Studio) | Proveedor tecnológico | — | Media | Motor de IA, sujeto a los límites del nivel gratuito |
| Equipo de desarrollo (Giancarlo Aguirre, César Dionicio y Ernesto Salazar) | Equipo Scrum | Entregar el MVP a tiempo con calidad | Alta | Desarrollo, QA y documentación |

## 2. Proceso de negocio principal: asesoría estratégica virtual automatizada
```mermaid
flowchart LR
  A[Captar: registro] --> B[Diagnosticar: onboarding + escaneo de competencia]
  B --> C[Analizar: posicionamiento + 4P]
  C --> D[Planificar: plan + inversión + promociones]
  D --> E{{¿Te parece este plan?}}
  E -- Ajustar / Regenerar --> D
  E -- Sí, aprobar --> F[Ejecutar: aliados del marketplace]
  E -- Sí, aprobar --> G[Exportar megaprompt a otra IA]
  F --> H[Medir: ventas contra meta]
  G --> H
  H -- Bajo la meta --> D
```

**Procesos de soporte:**
- **Monetización por comisión:** solicitud de cotización → trabajo cerrado por el aliado → cálculo de la comisión → registro.
- **Monetización por anuncios:** el aliado crea el anuncio → el admin lo aprueba → se muestra a emprendedores del mismo rubro y zona → se miden impresiones y clics.

## 3. Épicas
| ID | Épica | HU |
|---|---|---|
""" + "\n".join(f"| {ep} | {n} | {', '.join(h['id'] for h in HU if h['ep']==ep)} |" for ep, n in EPICAS.items()) + f"""

## 4. Resumen del backlog
**Total:** {len(HU)} HU · {total} Story Points. {resumen_m}

| ID | Épica | Narrativa (resumen) | MoSCoW | SP | Iter. | Responsable | Estado |
|---|---|---|---|---|---|---|---|
{tabla}

### Fuera del alcance del MVP
| Funcionalidad | Prioridad | Motivo |
|---|---|---|
{fuera}

## 5. Plan de iteraciones (carga en Story Points)
| Iteración | HU | SP |
|---|---|---|
{resumen_it}

## 6. División de tareas del equipo (propuesta)
| Integrante | HU asignadas | SP |
|---|---|---|
{resp}

- **Giancarlo Aguirre · Backend y seguridad:** autenticación, RBAC, telemetría base, escaneo de competencia, panel de aliados y anuncios.
- **César Dionicio · Frontend y UX:** onboarding, radar, marketplace, seguimiento y estados transversales.
- **Ernesto Salazar · IA, métricas y documentación:** prompts y servicio de IA, posicionamiento, 4P, plan, exportación del megaprompt, `/docs` y protocolo piloto.
- **Roles Scrum:** Product Owner: Giancarlo Aguirre. Scrum Master: rotativo por iteración. Todos hacen QA cruzado: ningún integrante aprueba su propia HU.

## 7. Definición de Terminado (DoD), común a todas las HU
- [ ] Código revisado por otro integrante (pull request aprobado).
- [ ] Migración y seed al día.
- [ ] Pruebas automatizadas de la HU en verde.
- [ ] Eventos de telemetría instrumentados según la Matriz de Métricas.
- [ ] Los 3 escenarios Gherkin verificados en QA por el PO.
- [ ] Documentación de API (OpenAPI) y `/docs` actualizados.

## 8. Historias de Usuario (detalle INVEST + Gherkin)
{''.join(detalle)}

## 9. Requisitos No Funcionales (RNF)
| ID | Categoría | Requisito medible | Cómo se verifica |
|---|---|---|---|
| RNF-01 | Rendimiento | Los endpoints sin IA responden en p95 < 800 ms con el servicio activo | Middleware de latencia (métrica A-09) y prueba de carga con 20 usuarios concurrentes |
| RNF-02 | Rendimiento | La generación del plan con IA termina en p95 < 60 s y muestra progreso por etapas | Métrica A-10 y pantalla 08 |
| RNF-03 | Rendimiento | La carga inicial de pantallas (LCP) es < 2.5 s en desktop con conexión 4G | Lighthouse en 5 pantallas clave |
| RNF-04 | Rendimiento / Disponibilidad | El primer acceso tras inactividad (cold start) es < 15 s o se muestra una pantalla de espera | Prueba manual tras 20 min sin uso. El antecedente fue ~1 min en la demo anterior |
| RNF-05 | Seguridad | Contraseñas con hash Argon2id o bcrypt (costo ≥ 12). Nunca se guardan en texto plano | Revisión de código y de la tabla de usuarios |
| RNF-06 | Seguridad | Sesión con token en cookie httpOnly, Secure y SameSite. Expira a las 24 h | Inspección del navegador y prueba de la HU-004 |
| RNF-07 | Seguridad | RBAC verificado en el servidor en el 100% de los endpoints protegidos. Sin IDOR | Tests de integración por rol (HU-003) |
| RNF-08 | Seguridad | Mitigación OWASP Top 10: validación de entradas, consultas parametrizadas (ORM), cabeceras de seguridad, rate limit en login e IA | Checklist OWASP en la Iteración 5 |
| RNF-09 | Seguridad / Privacidad | La API key de Gemini solo en el servidor, por variable de entorno (nunca en el repo ni en el frontend). A la IA no se envía el nombre del negocio ni datos personales. El megaprompt excluye datos personales | Revisión de código y prueba de la HU-017 |
| RNF-10 | Privacidad (legal) | Tratamiento de datos alineado a la Ley N.° 29733 de protección de datos personales del Perú: consentimiento en el registro y eliminación de cuenta | HU-001 y HU-027 |
| RNF-11 | Usabilidad | Un usuario nuevo completa el onboarding en ≤ 5 min | Piloto (métrica B-03) |
| RNF-12 | Usabilidad | SUS promedio del piloto ≥ meta aprobada en la métrica B-01 | Cuestionario SUS |
| RNF-13 | Accesibilidad | Contraste WCAG 2.1 AA (texto ≥ 4.5:1), navegación por teclado y etiquetas en todos los inputs | Lighthouse Accessibility ≥ 90 y revisión manual |
| RNF-14 | Usabilidad | Mensajes de error en lenguaje simple, sin detalles técnicos internos y con una acción de salida | Revisión de las pantallas 25 y de los formularios |
| RNF-15 | Compatibilidad | Funciona en las 2 últimas versiones de Chrome, Edge, Firefox y Safari | Prueba manual por navegador |
| RNF-16 | Compatibilidad / Responsive | Usable de 360 px a 1920 px de ancho | DevTools en 360, 768, 1366 y 1920 |
| RNF-17 | Mantenibilidad | Cobertura de pruebas ≥ 75% en la capa de servicios (Google: «encomiable») | Reporte de cobertura (métrica A-13) |
| RNF-18 | Mantenibilidad | Servicios independientes con capas internas (controlador, servicio, repositorio), tipado estricto, linter y formateador en CI, Conventional Commits | Pipeline de CI y revisión de PR |
| RNF-21 | Resiliencia | Si un servicio o la IA falla, los demás siguen operando y los eventos pendientes se reprocesan (reintento + cola de mensajes fallidos) | Prueba: apagar `svc-inteligencia` y verificar que login y marketplace siguen funcionando |
| RNF-19 | Mantenibilidad | API documentada con OpenAPI al 100% de los endpoints | `/docs` de la API |
| RNF-20 | Costo | El consumo de IA queda dentro del nivel gratuito de la Gemini API (costo S/ 0). Hay un límite diario por usuario | Panel de uso de Google AI Studio y límite de la HU-014 |
"""

# =====================================================================
# 03_METRICAS_Y_TRAZABILIDAD.md
# =====================================================================
METRICAS = [
 # id, bloque, categoria, nombre, formula, fuente, meta propuesta, hu
 ("A-01","A-Código","Producto","Tasa de onboarding completo","Usuarios con los 4 pasos completos / usuarios registrados × 100","Tabla de eventos: `user_registered`, `onboarding_completed`","≥ 70% [H]","HU-001, HU-005 a HU-008, HU-025"),
 ("A-02","A-Código","Producto","Tiempo hasta el primer plan (mediana)","Mediana de (`plan_generated.ts` − `user_registered.ts`)","Eventos con timestamp","≤ 10 min [S6][H]","HU-005, HU-008, HU-009, HU-013"),
 ("A-03","A-Código","Producto","Tasa de aprobación del plan","Planes aprobados / planes generados × 100","Eventos `plan_generated`, `plan_approved`","≥ 60% [H]","HU-014"),
 ("A-04","A-Código","UX","Ajustes promedio por plan aprobado","Σ `plan_adjusted` / planes aprobados","Eventos","≤ 2 [H]","HU-014"),
 ("A-05","A-Código","Producto","Tasa de exportación de megaprompt","Planes exportados al menos 1 vez / planes aprobados × 100","Eventos `megaprompt_exported`","≥ 40% [H]","HU-017, HU-018"),
 ("A-06","A-Código","Negocio","Conversión al marketplace","Emprendedores con ≥ 1 cotización / emprendedores con plan aprobado × 100","Eventos `quote_requested`","≥ 15% [H]","HU-020"),
 ("A-07","A-Código","Negocio","Ingreso por comisiones (S/)","Σ (monto del trabajo cerrado × % de comisión)","Tabla de trabajos cerrados","Escenario base: S/ 225/mes con 100 emprendedores activos [RN-01][H]","HU-021"),
 ("A-08","A-Código","Marketing","CTR de anuncios patrocinados","Clics / impresiones × 100","Eventos `ad_impression`, `ad_click`","≥ 1% [S5]","HU-022, HU-023"),
 ("A-09","A-Código","Técnica","Latencia p95 de la API sin IA","Percentil 95 de la duración por request (excluye rutas de IA)","Middleware de logs","< 800 ms [S4]","HU-002, HU-025"),
 ("A-10","A-Código","Técnica","Latencia p95 de generación con IA","Percentil 95 de la duración de las llamadas a la IA (Gemini API)","Log del servicio de IA","< 60 s con progreso visible [S4]","HU-009, HU-012, HU-013"),
 ("A-11","A-Código","Técnica","Tasa de errores 5xx","Respuestas 5xx / total de respuestas × 100","Middleware de logs","< 1% [S7]","HU-002, HU-003, HU-026"),
 ("A-12","A-Código","Técnica","Tasa de fallo de la IA","Llamadas fallidas o con JSON inválido / llamadas totales × 100","Log del servicio de IA","< 5% [H]","HU-009, HU-012"),
 ("A-13","A-Código","Calidad / proceso","Cobertura de pruebas","Líneas cubiertas / líneas totales de la capa de servicios × 100","Reporte de cobertura en CI","≥ 75% [S3]","Todas"),
 ("A-14","A-Código","Proceso ágil","Velocidad del equipo","SP de HU aprobadas por iteración","`docs/04_ESTADO_PROYECTO.md`","Línea base en la Iteración 2","Todas"),
 ("A-15","A-Código","Proceso ágil","HU aprobadas en QA al primer intento","HU aprobadas sin bug loop / HU entregadas × 100","`docs/04_ESTADO_PROYECTO.md`","≥ 70% [H]","Todas"),
 ("A-16","A-Código","Producto","Avance real contra meta del plan","Pedidos registrados / pedidos meta × 100 (por plan)","Tabla de ventas","Indicador informativo, sin meta global","HU-019"),
 ("B-01","B-Piloto","UX","SUS (System Usability Scale)","Puntaje SUS estándar 0–100, promedio de evaluadores","Cuestionario SUS (sección 3)","≥ 68; deseable ≥ 80 [S1]","Todas las de EP-02 a EP-05"),
 ("B-02","B-Piloto","UX","Tasa de éxito por tarea","Tareas completadas sin ayuda / tareas intentadas × 100","Plantilla de registro","≥ 80% [H]","Según tarea"),
 ("B-03","B-Piloto","UX","Tiempo por tarea","Mediana de segundos por tarea","Cronómetro del facilitador","T1 ≤ 5 min [H]; resto: línea base","Según tarea"),
 ("B-04","B-Piloto","UX","Errores por tarea","Promedio de errores (clic equivocado, retroceso, ayuda pedida)","Plantilla de registro","≤ 1 por tarea [H]","Según tarea"),
 ("B-05","B-Piloto","Producto","Utilidad percibida del plan","Promedio Likert 1–5 de «El plan me sirve para mi negocio»","Pregunta post-test","≥ 4.0 de 5 [H]","HU-013, HU-015, HU-016"),
 ("B-06","B-Piloto","Negocio / marketing","Intención de uso o de pago","% de evaluadores que responden 4 o 5 a «Usaría Rumbo cada mes»","Pregunta post-test","≥ 60% [H]","Todas"),
]

def metricas():
    tabla = "\n".join(f"| {m[0]} | {m[1]} | {m[2]} | {m[3]} | {m[4]} | {m[5]} | {m[6]} | {m[7]} |" for m in METRICAS)
    traz = doc_1b.trazabilidad()
    return f"""
# 03 · Matriz de Métricas Dual y Matriz de Trazabilidad

Proyecto **Rumbo** · Iteración 1A · Actualizado: {FECHA} · Estado: **pendiente de VISTO BUENO**

> Todas las metas están **pendientes de validación por el PO**. Cada meta indica su sustento entre corchetes: **[S#]** es una fuente externa (sección 1.1) y **[H]** es una hipótesis del equipo, sin benchmark público confiable para este tipo de producto, que se recalibra con la línea base real de las Iteraciones 2 a 4.

## 1. Matriz de Métricas
| ID | Bloque | Categoría | Nombre del KPI | Definición y fórmula | Fuente / instrumentación | Meta objetivo (pendiente de validación) | HU relacionadas |
|---|---|---|---|---|---|---|---|
{tabla}

### 1.1 Sustento de las metas
| Ref. | Fuente | Dato | Cómo se aplica |
|---|---|---|---|
| S1 | Sauro y Lewis (MeasuringU); Bangor, Kortum y Miller (2008) | El SUS promedio de unos 500 estudios es **68** (DE 12.5); 68 es el percentil 50, no un «aprobado» | Meta mínima 68 (igualar el promedio de la industria); deseable 80 |
| S2 | Nielsen (NN/g), «Why you only need to test with 5 users»; Faulkner (2003) | 5 usuarios encuentran cerca del **85%** de los problemas; con 10 usuarios, el peor grupo encontró el 80% | Piloto de 5 a 10 evaluadores |
| S3 | Google Testing Blog, «Code Coverage Best Practices» (2020) | **60%** aceptable, **75%** encomiable, **90%** ejemplar | Meta 75% en la capa de servicios |
| S4 | Nielsen, «Response Times: The 3 Important Limits» | **1 s** mantiene el flujo de pensamiento; **10 s** es el límite de atención; más allá se necesita indicador de progreso | API < 800 ms (bajo 1 s). La IA puede tardar hasta 60 s, pero solo con progreso por etapas (pantalla 08) |
| S5 | WordStream, benchmarks de Google Ads | CTR promedio: **3.17%** en búsqueda y **0.46%** en display | Los anuncios de Rumbo son de display, pero segmentados por rubro y zona: meta 1%, el doble del display promedio |
| S6 | Nielsen (S4) + RNF-11 | Onboarding ≤ 5 min + análisis ≤ 1 min | Mediana ≤ 10 min hasta el primer plan |
| S7 | Práctica SRE común | < 1% de errores equivale a ≥ 99% de requests exitosos | Meta 5xx < 1% |

### Eventos de telemetría mínimos (Bloque A)
Los 19 eventos del catálogo `contracts/eventos/catalogo.md`. Por ejemplo: `UsuarioRegistrado`, `SesionIniciada`, `LoginFallido`, `OnboardingCompletado`, `AnalisisCompletado`, `PlanGenerado`, `PlanAprobado`, `MegapromptExportado`, `VentaRegistrada`, `CotizacionSolicitada`, `TrabajoCerrado`, `AnuncioInteraccion`, `LlamadaIARealizada` y `RequestCompletado` (latencia y status de cada request).

Cada evento guarda: `user_id`, `role`, `event`, `payload` (JSON, sin datos personales), `duration_ms` y `created_at`.

## 2. Protocolo de Validación Piloto (Bloque B)
- **Evaluadores:** 5 a 10 personas (sustento S2). Idealmente reposteros o microemprendedores reales; si no se consiguen, estudiantes que simulen el perfil.
- **Modalidad:** presencial o por videollamada. 30 min por persona. Un facilitador y un observador del equipo.
- **Entorno:** build de la Iteración 5 con datos semilla del negocio «Dulce Mía Repostería».
- **Consentimiento:** se informa que se registran tiempos y errores, sin grabar el rostro y de forma anónima.

### Tareas
| ID | Tarea | Éxito = | Métricas |
|---|---|---|---|
| T1 | Regístrate y completa el onboarding de tu negocio | Llega a la pantalla 08 | B-02, B-03, B-04 |
| T2 | Indica en qué gama de precio está tu negocio frente a tu zona | Responde según la pantalla 11 | B-02, B-03 |
| T3 | ¿Cuál es la P más débil de tu negocio? | Identifica la P de menor puntaje (pantalla 12) | B-02, B-03 |
| T4 | Pide un ajuste al plan para no usar delivery y apruébalo | El plan queda «Aprobado» sin delivery | B-02, B-03, B-04 |
| T5 | ¿Cuánto te recomienda invertir este mes? | Dice el monto de la pantalla 15 | B-02, B-03 |
| T6 | Exporta tu plan como megaprompt y cópialo | El texto queda en el portapapeles | B-02, B-03, B-04 |
| T7 | Pide una cotización a un fotógrafo | La solicitud queda enviada | B-02, B-03 |

### Plantilla de registro (una fila por evaluador y tarea)
| Evaluador | Tarea | ¿Completó? (S/N) | ¿Con ayuda? (S/N) | Tiempo (s) | N.° de errores | Observaciones |
|---|---|---|---|---|---|---|
| E01 | T1 | | | | | |

### Cuestionario SUS (escala 1 = Muy en desacuerdo, 5 = Muy de acuerdo)
1. Creo que me gustaría usar este sistema con frecuencia.
2. Encontré el sistema innecesariamente complejo.
3. Pensé que el sistema era fácil de usar.
4. Creo que necesitaría ayuda de una persona técnica para poder usarlo.
5. Encontré que las funciones del sistema estaban bien integradas.
6. Pensé que había demasiada inconsistencia en el sistema.
7. Imagino que la mayoría de las personas aprendería a usarlo muy rápido.
8. Encontré el sistema muy engorroso de usar.
9. Me sentí muy seguro usando el sistema.
10. Necesité aprender muchas cosas antes de poder usar el sistema.

**Cálculo:** en los ítems impares se toma (respuesta − 1); en los pares, (5 − respuesta). Se suma todo y se multiplica por 2.5. El resultado va de 0 a 100.

**Preguntas post-test:** B-05 «El plan me sirve para mi negocio» (1–5). B-06 «Usaría Rumbo cada mes» (1–5). Abierta: «¿Qué cambiarías?».

## 3. Matriz de Trazabilidad v1 (Iteración 1B)

Endpoints tomados de `contracts/openapi/gateway-v1.yaml` y eventos de `contracts/eventos/catalogo.md`. Tablas según `07_MODELO_DATOS.md`.
| Épica | ID HU | Pantalla(s) | Tabla(s) BD | Endpoint(s) / Módulo | Casos de prueba QA | Métrica(s) |
|---|---|---|---|---|---|---|
{traz}
"""

# =====================================================================
# 01_ADR_DECISIONES.md
# =====================================================================
def adr():
    return f"""
# 01 · Registro de Decisiones de Arquitectura y Producto (ADR)

Proyecto **Rumbo** · Actualizado: {FECHA}

## Decisiones aprobadas por el PO
| ID | Fecha | Decisión | Opción elegida | Motivo | Trade-offs aceptados |
|---|---|---|---|---|---|
| ADR-001 | {FECHA_ADR} | Enfoque del producto | Plan estratégico de marketing automatizado (posicionamiento + 4P + inversión) | Feedback del profesor en la exposición | Se deja la generación de reels a otro equipo |
| ADR-002 | {FECHA_ADR} | Rubro del MVP | Repostería en Lima | Acotar la validación | Otros rubros quedan fuera del MVP |
| ADR-003 | {FECHA_ADR} | Tipo de aplicación | Web responsive, primero escritorio | Sugerencia del profesor: trabajo desde la computadora | La experiencia móvil es secundaria |
| ADR-004 | {FECHA_ADR} | Monetización | Comisión sobre servicios de aliados + anuncios patrocinados | Decisión del PO | El % de comisión y la tarifa de anuncios siguen pendientes |
| ADR-005 | {FECHA_ADR} | Identidad visual | Guía de estilo v1 (índigo, terracota, crema; Plus Jakarta Sans + Inter) | Aprobada con las 26 pantallas | — |
| ADR-006 | {FECHA_ADR} | Exportación | Exportar el plan aprobado como megaprompt de 8 secciones, sin datos personales | Pedido del PO; sirve de insumo a otra IA | Se mantiene una plantilla de prompt adicional |
| ADR-007 | {FECHA_ADR} (revisada el 04/12/2026) | Uso de Google | Google solo para la capa de IA: Gemini API de AI Studio en nivel gratuito, con API key en una variable de entorno. Sin créditos ni facturación | Decisión del PO: no hay créditos educativos y la prueba de Google Cloud pide un prepago | El resto del stack va fuera de Google. Costo de la IA: S/ 0 |
| ADR-008 | {FECHA_ADR} | Arquitectura monolítica | **Descartada** | El profesor la considera la peor opción para el curso | Se reemplaza por D-01 (servicios + REST + eventos) |
""" + "\n".join(f"| {a} | {FECHA_ADR} | {n} | {o} | Recomendación aprobada por el PO | {c} |" for a, n, o, c in decisiones.aprobadas()) + """
| ADR-019 | 04/12/2026 | Momento de generar el plan (HU-013) | Automático al terminar el análisis (mismo worker) + `POST /planes` de respaldo para análisis sin plan | Reduce A-02 (tiempo al primer plan) y el usuario no espera un clic más | El worker tarda unos 3 s más por análisis. Aprobada con el VISTO BUENO de la 3C |
| ADR-020 | 04/12/2026 | Cálculo de la inversión (HU-015, RN-03) | Por reglas, no por IA: monto = suma de las acciones del plan ≤ mínimo(presupuesto, 20% del capital); 15% del tope queda para promociones; retorno ×2,3 a ×3,2 | Explicable en la sustentación y verificable con pruebas; la IA no puede romper el tope | Los factores de retorno son supuestos: se calibran con el piloto (B-xx). Aprobada con el VISTO BUENO de la 3C |
| ADR-022 | 04/12/2026 | Cómo se arma el megaprompt (HU-017) | Plantilla determinista con los datos guardados, sin llamar a la IA; se borran correos y teléfonos de los textos libres | No inventa cifras, no cuesta créditos de GCP, responde en milisegundos y permite probar que no lleva datos personales (RN-06) | El texto es menos «redactado» que uno escrito por la IA; la IA de destino es la que redacta. Aprobada con el VISTO BUENO de la 4A |
| ADR-023 | 05/12/2026 | Datos que el marketplace necesita de otros servicios (HU-020, HU-023, HU-024) | svc-marketplace guarda una copia mínima del negocio (`clientes`: nombre, distrito, rubro) desde `OnboardingCompletado`, crea el perfil del aliado desde `UsuarioRegistrado` y se entera de la desactivación por el evento nuevo `UsuarioEstadoCambiado`. La solicitud sigue pendiente → respondida → aceptada → cerrada | Ningún servicio lee la BD de otro; la zona de los anuncios sale del negocio del token y no de un parámetro manipulable; el % de comisión se copia al cerrar | Los datos llegan con unos segundos de retraso (el QA espera hasta 40 s). El aliado nuevo empieza con categoría «Otros servicios» hasta que exista la edición de perfil. Aprobada con el VISTO BUENO de la 4B (05/12/2026) |
| ADR-024 | 05/12/2026 | Eliminación de cuenta (HU-027, Ley N.° 29733) | identidad hace borrado lógico del usuario (`estado = eliminado`, `deleted_at`), revoca sus sesiones y publica `UsuarioEliminado` (solo el `usuario_id`). negocio da de baja lógica al negocio, productos y ventas; inteligencia borra físicamente sus análisis, planes y megaprompts; marketplace oculta al aliado y borra la copia del cliente | Ningún servicio lee la BD de otro; los textos generados por la IA no se necesitan para auditoría y son los datos más sensibles del negocio | Hasta que vence, un token copiado sigue firmado: los servicios responden 404 y negocio no vuelve a crear el negocio (lápida). El correo queda reservado. Aprobada con el VISTO BUENO de la 5 (05/12/2026) |
| ADR-025 | 05/12/2026 | Despliegue gratuito (Iteración 6) | Render Free para los 6 servicios (región Virginia, rama `develop`, `render.yaml`), Neon Free (un proyecto, un rol y un esquema por servicio), Upstash Free (Redis Streams) y Vercel Hobby para la web. Los consumidores de eventos corren en un hilo dentro de cada API (`CONSUMIDOR_EN_PROCESO`). El gateway llama a las URLs públicas `*.onrender.com`. Los secretos los carga `CONFIGURAR_RENDER.bat` por la API de Render desde variables de usuario de Windows | Render ya no da background workers gratis y sus servicios gratis no reciben tráfico por la red privada. Costo S/ 0 | Un evento se procesa cuando su servicio despierta (hasta ~1 min). Las APIs internas quedan públicas pero exigen el JWT. Hay que despertar los servicios antes de la demo (`DESPERTAR_NUBE.bat`). Aprobada con el VISTO BUENO de la 6 (05/12/2026) |
| ADR-026 | 05/12/2026 | Borde y límites de uso en la nube | Un secreto compartido (`RUMBO_SECRETO_BORDE`) viaja de Vercel al gateway y del gateway a los servicios: sin él responden 403 (salvo `/health`). La IP del cliente la pone el middleware de Vercel. Límites: 10 cuentas creadas por IP por hora y 3 análisis con IA por usuario por día, además de los 60 por minuto. El login y el registro despiertan los 5 servicios a la vez (`/sistema/despertar`) | Las URLs de Render son públicas y permitían saltarse los límites inventando `X-Forwarded-For`. Proteger la cuota gratuita de Gemini, Neon, Upstash y Render antes de compartir el link | Los límites viven en memoria del gateway: se reinician si Render lo duerme. No hay tope global de Gemini; al agotarse la cuota gratuita, Gemini rechaza y la pantalla muestra el error. Aprobada con el VISTO BUENO del ajuste (05/12/2026) |
| ADR-027 | 08/12/2026 | Radar con datos reales de Google Maps | `RADAR_FUENTE=maps`: Gemini en Vertex AI con Grounding with Google Maps en el proyecto `rumbo-radar` (crédito de prueba de GCP de un compañero), con una cuenta de servicio de rol Vertex AI User. Si falla, respaldo automático en el dataset semilla (ADR-014). El resto de la IA sigue en AI Studio gratis | El crédito de US$ 300 no paga AI Studio pero sí Vertex. Un escaneo cuesta unos US$ 0,025. El dataset semilla se queda como respaldo y para el QA | Atribución «Fuente: Google Maps» por competidor. Precio estimado desde el nivel $–$$$$. Pendiente: guardar solo `placeId` (términos de Google). Si se acaba el crédito, el radar vuelve solo a datos de demostración. Aprobada con el VISTO BUENO del 08/12/2026 |
| ADR-021 | 04/12/2026 | Conteo de RN-04 | 5 cambios (ajustes + regeneraciones) por plan y por día calendario de Lima; la primera versión y los intentos fallidos no cuentan | Coincide con el texto «límite diario de regeneraciones» y no castiga fallas de la IA | Un usuario puede crear otro plan ampliando el radio (nuevo análisis). Aprobada con el VISTO BUENO de la 3C |

""" + "\n" + decisiones.md() + "\nTodas las decisiones de la Iteración 1A están aprobadas.\n"

# =====================================================================
# 04_ESTADO_PROYECTO.md
# =====================================================================
def estado():
    total = sum(h["sp"] for h in HU)
    return f"""
# 04 · Estado del Proyecto

Actualizado: {FECHA}

| Campo | Valor |
|---|---|
| Iteración actual | **6 · Despliegue** (aprobada; en producción en https://rumbo-ia-seven.vercel.app). Todo el backlog y la nube están en `develop` |
| Último VISTO BUENO | Iteración 6 · Despliegue en la nube ({FECHA}). Antes: 5 · Calidad y cierre, 4B · Marketplace y moderación, ajuste de proveedor de IA, 4A · Megaprompt y ventas, 3C · Plan, 3B · Análisis, 3A · Onboarding y 2 · Base, autenticación y telemetría |
| Módulos terminados | Diseño, backlog, arquitectura y contratos (0–1B). **Código (Iteración 2):** rumbo_common, api-gateway, svc-identidad, svc-telemetria (API + worker), web (pantallas 01, 02, 03, inicio con estado vacío, panel aliado base y panel admin), docker compose y CI. **Código (Iteración 3A):** svc-negocio (perfil, catálogo, finanzas, zona y cierre del onboarding con eventos), web (pantallas 04 a 07 e inicio con estado del onboarding). **Código (Iteración 3B):** svc-inteligencia (API + worker que consume `OnboardingCompletado`; escaneo con dataset semilla, amenaza, posicionamiento y diagnóstico 4P con `FakeAIProvider`), web (pantallas 08, 10, 11, 12, 25 e inicio con resumen). **Código (Iteración 3C):** svc-inteligencia genera el plan al terminar el análisis (objetivo, 3 estrategias, cronograma de 4 semanas), «¿Te parece este plan?» con aprobar, ajustar y regenerar (RN-04), inversión por reglas (RN-03) y promociones; web (pantallas 13 a 16 e inicio con acciones del plan). **Código (Iteración 4A):** svc-inteligencia arma el megaprompt de 8 secciones con plantilla e historial; svc-negocio suma un worker que consume `PlanAprobado` y el seguimiento de ventas contra la meta; web (pantallas 19 y 26). **Código (Iteración 4B):** svc-marketplace (API + worker): aliados, cotizaciones, comisiones, anuncios patrocinados y moderación; web (pantallas 17, 18, 20, 21 y 22). **Código (Iteración 5):** estados de error con código y pantalla 24 con avance; 404 amable; configuración de perfil y negocio con «Regenerar análisis y plan» y eliminación de cuenta (pantalla 23) |
| Pruebas | Iteración 2: 39 unitarias y QA de punta a punta 15/15 (A-09 = 234 ms, A-11 = 0%). Iteración 3A: 35 unitarias de svc-negocio y pruebas de reglas de la web; QA de punta a punta en la PC del PO: 17/17 casos de la 3A y 15/15 de regresión. Iteración 3B: 27 unitarias de svc-inteligencia y 1 nueva de telemetría (A-10, A-12); QA de punta a punta en la PC del PO: 17/17 de la 3B y regresión 15/15 y 17/17 (A-10 = 1,5 s). Iteración 3C: 38 unitarias nuevas de svc-inteligencia (65 en total), 1 de telemetría (A-04), 5 aserciones nuevas del gateway (POST /planes como ruta de IA) y 7 de la web; migración 0002 probada subir → bajar → subir con el rol del servicio. QA de punta a punta en la PC del PO: 16/16 de la 3C y regresión 15/15, 17/17 y 17/17 (plan listo 10,9 s después del onboarding). Iteración 4A: 15 unitarias nuevas de svc-inteligencia (80 en total), 16 de svc-negocio (51), 1 de telemetría (A-16) y 5 de la web; migración `0002_seguimiento` de negocio probada subir → bajar → subir con su rol. QA de punta a punta en la PC del PO: 16/16 de la 4A y regresión 15/15, 17/17, 17/17 y 16/16. Iteración 4B: 27 unitarias de svc-marketplace; QA 19/19. Iteración 5: 5 unitarias nuevas de svc-negocio (56), 1 de svc-inteligencia (95), 1 aserción del gateway y 8 de la web; QA de punta a punta en la PC del PO: 10/10 de la 5 y regresión 15/15, 17/17, 17/17, 16/16, 16/16 y 19/19 |
| Backlog | {len(HU)} HU · {total} SP (ver `02_BACKLOG_HU.md`) |
| Bugs abiertos | Ninguno. Corregidos: BUG-006 (en Render el gateway entregaba respuestas comprimidas en br o zstd como JSON; ya no reenvía `Accept-Encoding`) y BUG-007 (el consumidor cortaba cada espera de Redis con `TimeoutError`; conexión propia con tiempo de lectura mayor). BUG-005 (detectado por el primer CI en GitHub: una IP que no es válida en `X-Forwarded-For`, o el `testclient` de las pruebas, daba 500 en el login porque la columna es INET; ahora se guarda vacía). BUG-004 (el panel admin mostraba A-10 en % y no en segundos). BUG-003 (`iniciar.ps1` reutilizaba `$i` del bucle de espera para la respuesta de inteligencia). Corregidos en QA: BUG-001 migración sin permiso CREATE sobre la BD (503 en registro); BUG-002 script de QA sin UTF-8 en consola Windows; actualización de seguridad de Next.js 15.5.4 → 15.5.29 |

## Reconciliación UX/UI (delta v1.2)
- Todas las HU Must y Should tienen pantalla. **No hacen falta pantallas nuevas.**
- La HU-004 (cerrar sesión) usa el menú del avatar: es un componente, no una pantalla.
- La HU-018 (historial de exportaciones, Could) usa un panel dentro de la pantalla 26. Si se aprueba, se agrega en la Iteración 4 sin pantalla nueva.
- El 404 de la HU-026 reutiliza el diseño de la pantalla 25.

## Reporte de avance · Iteración 2
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-001, HU-002, HU-003, HU-004, HU-025 (17 SP) |
| HU pendientes del MVP | 22 (95 SP) |
| Tareas técnicas | TT-01 a TT-05 y TT-07 hechas. **TT-06** (revisada el 04/12/2026): IA real con la Gemini API, guía en `docs/guias/GEMINI_API.md`; `FakeAIProvider` sigue en pruebas y QA |
| Casos parciales | QA-001-1 (el onboarding llega en 3A) y QA-003-2 (IDOR con el primer recurso con dueño, en 3A) |
| Métricas medibles hoy | A-09, A-11 y embudo «Registro» (A-01 cuando exista el onboarding). A-13: cobertura de 92% a 97% en la lógica. A-14: velocidad de 17 SP |

## Reporte de avance · Iteración 3A
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-005, HU-006, HU-007, HU-008 (13 SP). Acumulado: 9 HU, 30 SP |
| Casos que se completan | QA-001-1 (registro → onboarding) y QA-003-2 (IDOR sobre productos: 404 igual que un id inexistente) |
| Eventos nuevos en el bus | `OnboardingPasoCompletado` (por paso) y `OnboardingCompletado` (con el resumen de los datos para svc-inteligencia) |
| Métricas medibles hoy | A-01 (onboarding completo) y embudo «Onboarding completo» |
| Fuera de alcance | Subir fotos (por ahora se pega un enlace; Iteración 5). El escaneo y el plan llegan en la 3B |

## Reporte de avance · Iteración 3B
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-009, HU-010, HU-011, HU-012 (23 SP). Acumulado: 13 HU, 53 SP |
| Servicio nuevo | svc-inteligencia: API (8003) + worker. Consume `OnboardingCompletado`; publica `AnalisisCompletado`, `AnalisisFallido` y `LlamadaIARealizada` |
| IA | `FakeAIProvider` (QA) o `GeminiProvider` (Gemini API, nivel gratuito) según `IA_PROVEEDOR`. El radar usa el dataset semilla (30 reposterías ficticias, «Datos de demostración»). Cambiar de proveedor no toca la capa de servicios |
| Métricas nuevas | A-10 (latencia p95 de la IA) y A-12 (tasa de fallo de la IA) en el panel admin; embudo «Análisis completado» |
| Cambios al modelo de datos | `analisis`: `usuario_id` (anti-IDOR), `etapa` e `intentos`. `posicionamientos`: `puntos` (jsonb). Contrato: `POST /analisis/{{id}}/ampliar` y campos `radio_km`, `fuente`, `centro_lat`, `centro_lng` |

## Reporte de avance · Iteración 3C
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-013, HU-014, HU-015, HU-016 (21 SP). Acumulado: 17 HU, 74 SP (66%). Velocidad: 17, 13, 23 y 21 SP |
| Flujo | Al terminar el análisis, el worker genera las promociones y la versión 1 del plan. Ajustar y regenerar responden 202 y la web hace polling. Aprobar publica `PlanAprobado` |
| Reglas | RN-03: inversión ≤ mínimo(presupuesto, 20% del capital), 15% reservado para promociones. RN-04: 5 cambios por plan y por día (hora de Lima). El ajuste «sin delivery» se verifica: si la IA lo ignora, se reintenta |
| Métricas nuevas | A-02 (tiempo al primer plan) y A-03 (aprobación) ya tienen datos; A-04 (ajustes por plan aprobado) se calcula desde esta iteración. Embudo «Plan generado» y «Plan aprobado» |
| Cambios al modelo de datos | Migración `0002_plan`: `planes.usuario_id`, `generando_desde`, `error_codigo`, un plan por análisis y `acciones.canal`. Contrato: `POST /planes` y campos nuevos en `Plan`, `Inversion` y `Promocion` (51 endpoints) |
| Decisiones | ADR-019, ADR-020 y ADR-021 (aprobadas con el VISTO BUENO del 04/12/2026) |
| Fuera de alcance | Exportar megaprompt (HU-017, Iteración 4): el botón se habilita al aprobar y avisa que llega en la 4. La meta en svc-negocio llega con la HU-019 |

## Reporte de avance · Iteración 4A
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-017, HU-018, HU-019 (12 SP). Acumulado: 20 HU, 86 SP (77%). Velocidad: 17, 13, 23, 21 y 12 SP |
| Megaprompt | 8 secciones con los datos guardados del análisis y del plan (ADR-022). Vista previa en vivo sin guardar; «Generar» guarda en el historial y publica `MegapromptExportado` (A-05). Solo para planes aprobados (409 «Aprueba tu plan para exportarlo») |
| Seguimiento | `negocio-worker` consume `PlanAprobado` (ahora con la inversión por semana y la estrategia principal). Cada venta es un pedido; la serie real contra meta y la sugerencia de refuerzo (desde la semana 3, < 70%) salen de reglas puras |
| Métricas nuevas | A-05 con datos, A-16 (mediana del avance por negocio, informativa) y embudo «Megaprompt exportado» |
| Cambios al modelo de datos | Negocio: migración `0002_seguimiento` (`metas_plan.estrategia_principal`, `aprobado_at`, tabla `metas_semana`, índice de ventas por plan). Contrato: `?vista_previa=true`, `Seguimiento` y `Megaprompt` ampliados, `PlanAprobado` con 2 campos opcionales |
| Decisiones | ADR-022 (aprobada con el VISTO BUENO del 04/12/2026) |

## Ajuste · Proveedor de IA (aprobado el 05/12/2026)
| Indicador | Valor |
|---|---|
| Cambio | `svc-inteligencia` usa la Gemini API de AI Studio en nivel gratuito (`GeminiProvider`) en lugar de Vertex AI. `IA_PROVEEDOR` elige `fake` (QA) o `gemini` |
| Motivo | El PO no tiene créditos educativos; el crédito de US$300 no cubre la Gemini API de AI Studio y la prueba de Google Cloud pide un prepago de PEN 100 |
| Seguridad | La key vive en la variable de entorno de usuario `GEMINI_API_KEY`: nunca en el repo, en `.env` ni en el compose. `publicar.ps1` bloquea commits con una API key de Google |
| Privacidad | El nombre del negocio no viaja a la IA (RN-06); el piloto SUS usa negocios de demostración |
| Radar | Sigue con el dataset semilla (ADR-014). Foursquare Places queda como alternativa después de la 4B |
| Pruebas | 14 unitarias nuevas de svc-inteligencia (94 en total). Regresión con fake sin cambios. Prueba real 4/4: análisis en 12 s, plan en 6.7 s y llamadas de 2.4 a 4.9 s (A-10) |
| Decisiones | ADR-007, ADR-013 y ADR-014 revisadas (aprobadas con el VISTO BUENO del 05/12/2026) |

## Reporte de avance · Iteración 4B
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-020, HU-021, HU-022, HU-023, HU-024 (21 SP). Acumulado: 25 HU, 107 SP (96%). Velocidad: 17, 13, 23, 21, 12 y 21 SP. QA 19/19 |
| Servicio nuevo | **svc-marketplace** (puerto 8004) + `marketplace-worker`. Seed: 6 aliados de demostración (ficticios) y un anuncio activo para «Lima Norte» |
| Cotizaciones (HU-020, HU-021) | pendiente → respondida → aceptada → cerrada. Al cerrar se calcula la comisión con el % vigente (RN-01: 10%) y se copia al trabajo. Anti-IDOR: una solicitud ajena responde 404 |
| Anuncios (HU-022, HU-023) | Borrador o «En revisión»; mínimo S/ 20 por semana (RN-02, también `CHECK` en la BD). Máximo 2 por pantalla, de la zona del negocio, de aliados distintos y rotando por impresiones; siempre «Patrocinado» (RN-05). Impresión y clic se registran para el CTR |
| Moderación (HU-024) | El admin aprueba (activo por N semanas) o rechaza con motivo obligatorio; el aliado ve el resultado en su panel. El admin activa o desactiva usuarios: se cierran sus sesiones y el aliado desaparece del marketplace (`UsuarioEstadoCambiado`) |
| Métricas nuevas | A-07 (comisiones, S/, informativa), A-08 (CTR, meta ≥ 1%) y embudo «Aliado contratado». A-06 con datos |
| Cambios al modelo de datos | Marketplace: migración `0001_marketplace_inicial` (esquema v1 + `clientes` y `anuncios.revisado_at`). Identidad: sin migración. Contrato: 55 endpoints (+`GET /solicitudes/{{id}}`, `/aceptar`, `/anuncios/{{id}}/enviar`, `GET /admin/usuarios`) y 20 eventos (+`UsuarioEstadoCambiado`) |
| Decisiones | ADR-023 (aprobada con el VISTO BUENO del 05/12/2026) |
| Fuera de alcance | Edición del perfil del aliado y «Mis servicios»; pasarela de pago real del anuncio (la demo lo indica) |

## Reporte de avance · Iteración 5
| Indicador | Valor |
|---|---|
| HU aprobadas | HU-026 (Must, 2 SP) y HU-027 (Should, 3 SP). Acumulado: 27 HU, 112 SP (100% del backlog). Velocidad: 17, 13, 23, 21, 12, 21 y 5 SP. QA 10/10 |
| Errores (HU-026) | Toda pantalla con datos muestra la pantalla 25: mensaje para la persona, «Reintentar», «Volver al inicio» y el código (`ANL-SIN`, `HTTP-503`, `RED-000`). Sin trazas internas. Límite de error global (`error.tsx`) y 404 amable. La pantalla 24 muestra el avance del onboarding («Llevas X de 4 pasos») |
| Configuración (HU-027) | Pantalla 23 con pestañas Perfil (nombre), Mi negocio (nombre, distrito y capital; solo emprendedor) y Privacidad. Al guardar se sugiere regenerar: `POST /negocio/reanalizar` vuelve a publicar `OnboardingCompletado` y el plan anterior se archiva. Editar después del onboarding publica `NegocioActualizado` |
| Eliminar cuenta | Confirmación escribiendo el correo («El correo no coincide» si no coincide). Ver ADR-024: baja lógica en identidad y negocio, borrado físico en inteligencia |
| Cambios al modelo de datos | Sin migraciones. Contrato: 56 endpoints (+`POST /negocio/reanalizar`). `UsuarioEliminado` ahora lo consumen negocio e inteligencia |
| Decisiones | ADR-024 (aprobada con el VISTO BUENO del 05/12/2026) |
| Fuera de alcance | Cambiar el correo o la contraseña; edición del perfil del aliado |

## Reporte de avance · Iteración 6
| Indicador | Valor |
|---|---|
| Alcance | Tarea técnica sin HU: poner Rumbo en la nube a costo S/ 0 (ADR-025) |
| Nube | Render Free: `rumbo-gateway`, `rumbo-identidad`, `rumbo-negocio`, `rumbo-inteligencia`, `rumbo-marketplace`, `rumbo-telemetria`. Neon Free (PostgreSQL), Upstash Free (Redis Streams), Vercel Hobby (web) |
| Cambios de código | Consumidores de eventos en un hilo de la API (`iniciar_en_hilo`, `CONSUMIDOR_EN_PROCESO`); puerto `$PORT` en los Dockerfile; el seed no crea cuentas con la contraseña de ejemplo en producción; `publicar.ps1` bloquea también claves de Render, URLs con clave de Upstash y Neon y llaves privadas |
| Herramientas | `render.yaml` y `scripts/nube.py` con `PREPARAR_NUBE.bat`, `CONFIGURAR_RENDER.bat`, `ESTADO_NUBE.bat`, `DESPERTAR_NUBE.bat` y `QA_NUBE.bat`. Guía: `docs/guias/DESPLIEGUE_NUBE.md` |
| Secretos | Solo en variables de entorno de usuario de Windows y en Render. Ninguno en el repo, en logs ni en el chat |
| Decisiones | ADR-025 (aprobada con el VISTO BUENO del 05/12/2026) |
| Resultado en la nube | QA a través de Vercel con Gemini real: 15/15 (Iteración 2) y 10/10 (Iteración 5). Regenerar análisis: 10,3 s. Eliminación de cuenta propagada en 8,1 s. Arranque en frío: hasta ~1 min por servicio; con `DESPERTAR_NUBE.bat` los 6 despiertan a la vez en menos de 40 s |

## Ajuste de seguridad · antes de compartir el link (ADR-026, aprobado el 05/12/2026)
| Indicador | Valor |
|---|---|
| Borde | `RUMBO_SECRETO_BORDE` en Vercel y en los 6 servicios de Render. Sin él: 403 `GW-BORDE` en el gateway y `SRV-BORDE` en los servicios |
| Límites | 10 cuentas por IP por hora (`GW-REGISTROS`), 3 análisis con IA por usuario por día (`GW-ANALISIS`), 60 solicitudes por minuto (`GW-429`). Solo cuentan lo que se creó. En local los dos primeros se suben a 1000 para el QA |
| Arranque en frío | El login y el registro llaman a `/sistema/despertar` y muestran «Preparando Rumbo…» si tarda |
| Herramientas | `COPIAR_SECRETO_VERCEL.bat`; `QA_NUBE.bat` agrega QA-SEG-1 a QA-SEG-3 |
| Resultado en la nube | QA a través de Vercel: 15/15 (Iteración 2), 10/10 (Iteración 5) y 3/3 (QA-SEG). Gateway y servicios directos: 403 |
| Etiquetas | «Datos de demostración» solo en el Radar, la única pantalla que muestra competidores con nombre. Posicionamiento, 4P, Promociones y Plan muestran «Generado con IA» (Gemini en la nube) |

## Radar con Google Maps (ADR-027, aprobado el 08/12/2026)
| Indicador | Valor |
|---|---|
| Código | `fuente_maps.py` (Vertex REST + token de cuenta de servicio con PyJWT, sin dependencias nuevas), `FuenteConRespaldo`, `RADAR_FUENTE`, `fuente_url` en el contrato de competidores, atribución en el Radar |
| Herramientas | `GUARDAR_LLAVE_GCP.bat`, `PROBAR_RADAR.bat`; `CONFIGURAR_RENDER.bat` carga la llave en `rumbo-inteligencia`. Guía: `docs/guias/GCP_VERTEX_AI.md` |
| Pruebas | 7 unitarias nuevas sin red (token, cuerpo con `googleMaps` y `latLng`, validación, atribución, respaldo) |
| Resultado | `PROBAR_RADAR`: modelo `gemini-3.8-flash` (`gemini-2.5-flash` da 404), 10 pastelerías reales en 1,5 km. `QA_NUBE`: 15/15, 10/10 y 3/3; regenerar análisis con Maps en 22,9 s. El PO comprobó en la web lugares reales, «Fuente: Google Maps» en todos y sin «Datos de demostración» |

## Próximo paso exacto
1. Presentación final: abrir el login 1 o 2 minutos antes para despertar los servicios.
2. Vigilar el crédito de GCP del proyecto `rumbo-radar` (dura 90 días o US$ 300); al terminarse, el radar vuelve solo a datos de demostración.
3. Pendiente técnico conocido: guardar solo `placeId` de Google Maps (términos de Grounding with Google Maps).
"""

if __name__ == "__main__":
    w("01_ADR_DECISIONES.md", adr())
    w("02_BACKLOG_HU.md", backlog())
    w("03_METRICAS_Y_TRAZABILIDAD.md", metricas())
    w("04_ESTADO_PROYECTO.md", estado())
    import valor
    w("05_VALOR_Y_MODELO_NEGOCIO.md", valor.md())
    w("06_ARQUITECTURA.md", doc_1b.arquitectura())
    w("07_MODELO_DATOS.md", doc_1b.modelo())
    w("08_PLAN_ITERACIONES_Y_PRUEBAS.md", doc_1b.plan())
    print("HU:", len(HU), "SP:", sum(h["sp"] for h in HU))
