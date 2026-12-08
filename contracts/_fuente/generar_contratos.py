# -*- coding: utf-8 -*-
"""Genera los contratos v1 de Rumbo:
  contracts/openapi/gateway-v1.yaml      (OpenAPI 3.1, API pública del API Gateway)
  contracts/eventos/<Evento>.schema.json (JSON Schema 2020-12 de cada evento)
  contracts/eventos/catalogo.md          (quién publica y quién consume)
Uso: python generar_contratos.py"""
import json, os
import yaml

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# Esquemas de datos (DTO) compartidos
# ---------------------------------------------------------------------------
UUID = {"type": "string", "format": "uuid"}
SOLES = {"type": "number", "minimum": 0, "multipleOf": 0.01, "description": "Monto en soles (S/)"}
FECHA = {"type": "string", "format": "date"}
FH = {"type": "string", "format": "date-time"}

def obj(props, req=None, **kw):
    o = {"type": "object", "properties": props, "additionalProperties": False}
    if req: o["required"] = req
    o.update(kw)
    return o

def ref(n): return {"$ref": f"#/components/schemas/{n}"}
def arr(s): return {"type": "array", "items": s}

S = {
 "Problema": obj({"type": {"type": "string", "format": "uri"}, "title": {"type": "string"}, "status": {"type": "integer"},
                  "detail": {"type": "string"}, "codigo": {"type": "string", "example": "ANL-504"},
                  "errores": arr(obj({"campo": {"type": "string"}, "mensaje": {"type": "string"}})),
                  "correlation_id": UUID}, ["title", "status"],
                 description="Error estándar RFC 9457 (application/problem+json). Nunca incluye trazas internas (HU-026)."),
 "Rol": {"type": "string", "enum": ["emprendedor", "aliado", "admin"]},
 "RegistroIn": obj({"nombre": {"type": "string", "minLength": 2, "maxLength": 120}, "email": {"type": "string", "format": "email"},
                    "password": {"type": "string", "minLength": 8, "maxLength": 72, "pattern": "^(?=.*[A-Za-z])(?=.*\\d).+$"},
                    "rol": {"type": "string", "enum": ["emprendedor", "aliado"]}, "acepta_terminos": {"const": True}},
                   ["nombre", "email", "password", "rol", "acepta_terminos"]),
 "LoginIn": obj({"email": {"type": "string", "format": "email"}, "password": {"type": "string"}}, ["email", "password"]),
 "Usuario": obj({"id": UUID, "nombre": {"type": "string"}, "email": {"type": "string", "format": "email"}, "rol": ref("Rol")},
                ["id", "nombre", "email", "rol"]),
 "PerfilNegocioIn": obj({"nombre": {"type": "string", "minLength": 1, "maxLength": 120}, "distrito": {"type": "string", "minLength": 1},
                         "antiguedad": {"type": "string", "enum": ["menos_1_anio", "1_a_3_anios", "mas_3_anios"]},
                         "canales": arr({"type": "string", "enum": ["instagram", "whatsapp", "ferias", "tienda", "delivery"]})},
                        ["nombre", "distrito", "antiguedad", "canales"]),
 "Negocio": obj({"id": UUID, "nombre": {"type": "string"}, "rubro": {"type": "string"}, "distrito": {"type": "string"},
                 "antiguedad": {"type": "string"}, "canales": arr({"type": "string"}),
                 "onboarding_paso": {"type": "integer", "minimum": 0, "maximum": 4},
                 "onboarding_completado": {"type": "boolean"}, "productos": {"type": "integer", "description": "Productos activos"},
                 "finanzas": {"oneOf": [ref("FinanzasIn"), {"type": "null"}]},
                 "zona": {"oneOf": [ref("ZonaIn"), {"type": "null"}]}},
                ["id", "onboarding_paso", "onboarding_completado", "productos"],
                description="Incluye finanzas y zona para retomar el onboarding donde quedó (HU-005 esc. 3)."),
 "ProductoIn": obj({"nombre": {"type": "string", "minLength": 1, "maxLength": 120}, "costo": SOLES,
                    "precio": {**SOLES, "exclusiveMinimum": 0}, "foto_url": {"type": "string", "format": "uri"}},
                   ["nombre", "costo", "precio"]),
 "Producto": obj({"id": UUID, "nombre": {"type": "string"}, "costo": SOLES, "precio": SOLES,
                  "margen_pct": {"type": "number"}, "a_perdida": {"type": "boolean"}, "foto_url": {"type": "string"}},
                 ["id", "nombre", "costo", "precio", "margen_pct", "a_perdida"]),
 "FinanzasIn": obj({"capital": SOLES, "presupuesto_mensual": SOLES,
                    "objetivo": {"type": "string", "enum": ["primeras_ventas", "clientes_frecuentes", "subir_precio"]}},
                   ["capital", "presupuesto_mensual", "objetivo"],
                   description="Regla HU-007: presupuesto_mensual ≤ capital (se valida en servidor → 422)."),
 "ZonaIn": obj({"lat": {"type": "number", "minimum": -90, "maximum": 90}, "lng": {"type": "number", "minimum": -180, "maximum": 180},
                "radio_km": {"type": "number", "minimum": 0.5, "maximum": 10}, "distrito_respaldo": {"type": "string"}}, ["radio_km"]),
 "VentaIn": obj({"monto": {**SOLES, "exclusiveMinimum": 0}, "producto_id": UUID,
                 "fecha": FECHA | {"description": "Opcional: entre el inicio del plan y hoy. Por defecto, hoy (hora de Lima)"}}, ["monto"]),
 "Seguimiento": obj({"plan_id": UUID, "pedidos": {"type": "integer"}, "pedidos_meta": {"type": "integer"}, "ventas_total": SOLES,
                     "avance_pct": {"type": "number", "description": "A-16: pedidos ÷ meta × 100"},
                     "semana_actual": {"type": "integer", "minimum": 1, "maximum": 4}, "terminado": {"type": "boolean"},
                     "inicio": FECHA, "fin": FECHA,
                     "inversion_usada": SOLES | {"description": "Inversión del cronograma hasta la semana actual"}, "inversion_total": SOLES,
                     "serie": arr(obj({"semana": {"type": "integer"}, "real": {"type": ["integer", "null"]}, "meta": {"type": "integer"}})),
                     "sugerencia": {"type": ["string", "null"], "description": "HU-019 esc. 2: desde la semana 3 y por debajo del 70%"},
                     "estrategia_principal": {"type": ["string", "null"]},
                     "recientes": arr(obj({"id": UUID, "monto": SOLES, "fecha": FECHA, "producto": {"type": ["string", "null"]}}))},
                    ["plan_id", "pedidos", "pedidos_meta", "avance_pct", "semana_actual", "serie"]),
 "EstadoAnalisis": obj({"id": UUID, "estado": {"type": "string", "enum": ["pendiente", "escaneando", "analizando", "completado", "fallido"]},
                        "progreso_pct": {"type": "integer", "minimum": 0, "maximum": 100},
                        "etapas": arr(obj({"nombre": {"type": "string"}, "estado": {"type": "string", "enum": ["hecha", "en_curso", "pendiente"]},
                                           "detalle": {"type": "string"}})),
                        "competidores_encontrados": {"type": "integer"}, "error_codigo": {"type": ["string", "null"]},
                        "radio_km": {"type": "number"}, "centro_lat": {"type": "number"}, "centro_lng": {"type": "number"},
                        "fuente": {"type": ["string", "null"], "enum": ["maps_grounding", "dataset_semilla", None]}},
                       ["id", "estado", "progreso_pct"]),
 "Competidor": obj({"id": UUID, "nombre": {"type": "string"}, "lat": {"type": "number"}, "lng": {"type": "number"},
                    "distancia_km": {"type": "number"}, "precio_promedio": SOLES, "calificacion": {"type": "number"},
                    "num_resenas": {"type": "integer"},
                    "amenaza": {"type": "string", "enum": ["alta", "media", "baja"]},
                    "fuente_url": {"type": "string", "format": "uri", "nullable": True,
                                   "description": "ADR-027: enlace de Google Maps para la atribución; null con el dataset semilla"}},
                   ["id", "nombre", "distancia_km", "amenaza"]),
 "Posicionamiento": obj({"x_precio": {"type": "number"}, "y_calidad": {"type": "number"},
                         "cuadrante": {"type": "string", "enum": ["premium", "valor", "economico", "riesgo"]},
                         "lectura": {"type": "string"}, "es_referencial": {"type": "boolean"},
                         "competidores": arr(obj({"x": {"type": "number"}, "y": {"type": "number"}}))},
                        ["x_precio", "y_calidad", "cuadrante", "lectura", "es_referencial"]),
 "Diagnostico4P": arr(obj({"p": {"type": "string", "enum": ["producto", "precio", "plaza", "promocion"]},
                           "puntaje": {"type": "integer", "minimum": 0, "maximum": 10},
                           "hallazgos": arr(obj({"texto": {"type": "string"}, "evidencia": {"type": "string"}}, ["texto", "evidencia"]))},
                          ["p", "puntaje", "hallazgos"])),
 "Plan": obj({"id": UUID, "analisis_id": UUID, "estado": {"type": "string", "enum": ["borrador", "aprobado", "archivado"]},
              "version": {"type": "integer", "minimum": 0, "description": "0 = la primera versión se está generando o falló"},
              "objetivo": {"type": "string"}, "pedidos_meta": {"type": ["integer", "null"]},
              "estrategias": arr(obj({"p": {"type": "string", "enum": ["producto", "precio", "plaza", "promocion"]},
                                      "descripcion": {"type": "string"}}, ["p", "descripcion"])),
              "acciones": arr(obj({"id": UUID, "descripcion": {"type": "string"}, "semana": {"type": "integer", "minimum": 1, "maximum": 4},
                                   "costo_estimado": SOLES, "canal": {"type": "string"},
                                   "p": {"type": "string", "enum": ["producto", "precio", "plaza", "promocion"]},
                                   "promocion_id": {"type": ["string", "null"], "format": "uuid"}, "completada": {"type": "boolean"}},
                                  ["id", "descripcion", "semana", "costo_estimado", "canal", "p"])),
              "origen": {"type": ["string", "null"], "enum": ["generado", "ajustado", "regenerado", None]},
              "motivo_ajuste": {"type": ["string", "null"]}, "generado_at": {"type": ["string", "null"], "format": "date-time"},
              "aprobado_at": {"type": ["string", "null"], "format": "date-time"},
              "regeneraciones_restantes_hoy": {"type": "integer", "minimum": 0, "maximum": 5, "description": "RN-04"},
              "puede_exportar": {"type": "boolean"},
              "generando": {"type": "boolean", "description": "Hay una versión en generación (202 + polling)"},
              "demorado": {"type": "boolean", "description": "HU-013 esc. 3: la generación lleva más de 60 s"},
              "error_codigo": {"type": ["string", "null"], "example": "PLN-IA"},
              "presupuesto_mensual": SOLES, "inversion_total": SOLES},
             ["id", "analisis_id", "estado", "version", "objetivo", "estrategias", "acciones", "regeneraciones_restantes_hoy",
              "puede_exportar", "generando", "demorado"]),
 "NuevoPlanIn": obj({"analisis_id": UUID}, description="Opcional: por defecto, el último análisis del usuario."),
 "AjustePlanIn": obj({"ajustes_rapidos": arr({"type": "string", "enum": ["menos_presupuesto", "mas_rapido", "sin_delivery", "otro_objetivo"]}),
                      "comentario": {"type": "string", "maxLength": 500}}, description="Al menos uno de los dos campos (HU-014)."),
 "Inversion": obj({"monto_total": SOLES, "pct_capital": {"type": "number", "maximum": 20, "description": "RN-03"},
                   "tope": SOLES | {"description": "RN-03: mínimo entre el presupuesto declarado y el 20% del capital"},
                   "capital": SOLES, "distribucion": arr(obj({"canal": {"type": "string"}, "monto": SOLES})),
                   "retorno_min": SOLES, "retorno_max": SOLES, "retorno_por_semana": arr(SOLES) | {"minItems": 4, "maxItems": 4},
                   "aviso": {"type": "string", "const": "Estimación referencial. Ajusta según tus resultados reales."}},
                  ["monto_total", "pct_capital", "tope", "distribucion", "retorno_min", "retorno_max", "aviso"]),
 "Promocion": obj({"id": UUID, "titulo": {"type": "string"}, "justificacion": {"type": "string"},
                   "tipo": {"type": "string", "enum": ["precio", "temporada", "clientes_nuevos"]}, "costo_estimado": SOLES,
                   "basada_en_resenas": {"type": "boolean", "description": "false = la zona no tiene reseñas (HU-016 esc. 3)"},
                   "en_plan": {"type": "boolean"}}, ["id", "titulo", "justificacion", "tipo", "costo_estimado", "basada_en_resenas"]),
 "MegapromptIn": obj({"ia_destino": {"type": "string", "enum": ["generico", "chatgpt", "gemini", "claude"]},
                      "secciones": arr({"type": "string", "enum": ["perfil", "posicionamiento", "analisis_4p", "plan", "presupuesto"]}) | {"minItems": 1, "uniqueItems": True},
                      "tarea": {"type": "string", "minLength": 3, "maxLength": 120,
                                "description": "calendario, copys, plan_accion o un texto libre (se le quitan correos y teléfonos)"}},
                     ["ia_destino", "secciones", "tarea"]),
 "Megaprompt": obj({"id": {"type": ["string", "null"], "format": "uuid", "description": "null en la vista previa (no se guarda)"},
                    "plan_id": UUID, "ia_destino": {"type": "string"}, "tarea": {"type": "string"},
                    "secciones": arr({"type": "string"}), "contenido_md": {"type": "string", "description": "8 secciones; sin datos personales (RN-06)"},
                    "palabras": {"type": "integer"}, "created_at": FH}, ["id", "plan_id", "contenido_md", "palabras", "created_at"]),
 "Aliado": obj({"id": UUID, "nombre_comercial": {"type": "string"}, "categoria": {"type": "string"}, "distrito": {"type": "string"},
                "calificacion": {"type": ["number", "null"]}, "precio_desde": {**SOLES, "type": ["number", "null"]}, "logo_url": {"type": ["string", "null"]},
                "patrocinado": {"type": "boolean"}, "disponible": {"type": "boolean", "description": "false: aliado desactivado (HU-020 esc. 3)"},
                "descripcion": {"type": ["string", "null"]}},
               ["id", "nombre_comercial", "categoria", "distrito"]),
 "SolicitudIn": obj({"aliado_id": UUID, "detalle": {"type": "string", "minLength": 1, "maxLength": 1000}, "fecha_deseada": FECHA,
                     "presupuesto": {**SOLES, "type": ["number", "null"]}}, ["aliado_id", "detalle"],
                    description="El negocio sale del token (copia armada desde OnboardingCompletado). Detalle vacío → 422 «Describe lo que necesitas»."),
 "Solicitud": obj({"id": UUID, "aliado": {"type": "string"}, "cliente": {"type": "string"}, "detalle": {"type": "string"},
                   "estado": {"type": "string", "enum": ["pendiente", "respondida", "aceptada", "rechazada", "cerrada", "cancelada"]},
                   "aliado_id": UUID, "fecha_deseada": {**FECHA, "type": ["string", "null"]}, "presupuesto": {**SOLES, "type": ["number", "null"]},
                   "respuesta": {"type": ["object", "null"], "properties": {"precio": SOLES, "fecha_propuesta": {**FECHA, "type": ["string", "null"]},
                                                                          "mensaje": {"type": ["string", "null"]}}},
                   "monto_cerrado": {**SOLES, "type": ["number", "null"]}, "created_at": FH},
                  ["id", "aliado_id", "aliado", "cliente", "estado", "detalle", "created_at"]),
 "RespuestaIn": obj({"precio": {**SOLES, "exclusiveMinimum": 0}, "fecha_propuesta": FECHA, "mensaje": {"type": "string", "maxLength": 1000}}, ["precio"]),
 "CierreIn": obj({"monto": {**SOLES, "exclusiveMinimum": 0}}, ["monto"]),
 "Cierre": obj({"trabajo_id": UUID, "monto": SOLES, "comision_pct": {"type": "number"}, "comision_monto": SOLES},
               ["trabajo_id", "monto", "comision_pct", "comision_monto"]),
 "PanelAliado": obj({"solicitudes_nuevas": {"type": "integer"}, "trabajos_cerrados": {"type": "integer"}, "ingresos_mes": SOLES,
                     "comision_mes": SOLES, "aliado": {"type": "string"}, "anuncio_activo": {"oneOf": [ref("Anuncio"), {"type": "null"}]},
                     "avisos": {**arr({"type": "string"}), "description": "Resultado de la revisión de sus anuncios (últimos 7 días, HU-024 esc. 1)"}}),
 "AnuncioIn": obj({"titulo": {"type": "string", "minLength": 3, "maxLength": 80}, "categoria": {"type": "string"},
                   "distrito": {"type": "string"}, "semanas": {"type": "integer", "minimum": 1, "maximum": 8},
                   "presupuesto": SOLES, "enviar": {"type": "boolean", "default": True, "description": "false = «Guardar borrador»"}},
                  ["titulo", "categoria", "distrito", "semanas", "presupuesto"],
                  description="RN-02: presupuesto ≥ S/ 20 × semanas (422 si no cumple). categoria: fotografia | diseno | delivery | empaques | imprenta | otros. distrito: un distrito o «Lima Norte»."),
 "Anuncio": obj({"id": UUID, "titulo": {"type": "string"}, "estado": {"type": "string", "enum": ["borrador", "en_revision", "activo", "rechazado", "finalizado"]},
                 "motivo_rechazo": {"type": ["string", "null"]}, "impresiones": {"type": "integer"}, "clics": {"type": "integer"},
                 "inicia_at": {"type": ["string", "null"], "format": "date-time"}, "termina_at": {"type": ["string", "null"], "format": "date-time"},
                 "categoria": {"type": "string"}, "distrito": {"type": "string"}, "semanas": {"type": "integer"}, "presupuesto": SOLES,
                 "aliado": {"type": ["string", "null"]}, "created_at": {**FH, "type": ["string", "null"]}},
                ["id", "titulo", "estado"]),
 "AnuncioPatrocinado": obj({"anuncio_id": UUID, "aliado": ref("Aliado"), "titulo": {"type": "string"}, "etiqueta": {"const": "Patrocinado"}},
                           ["anuncio_id", "aliado", "titulo", "etiqueta"], description="RN-05: siempre etiquetado."),
 "InteraccionIn": obj({"tipo": {"type": "string", "enum": ["impresion", "clic"]}}, ["tipo"]),
 "RechazoIn": obj({"motivo": {"type": ["string", "null"], "maxLength": 500}}, description="Motivo vacío o ausente → 422 «Escribe el motivo del rechazo» (HU-024 esc. 2)."),
 "UsuarioEstadoIn": obj({"estado": {"type": "string", "enum": ["activo", "bloqueado"]}}, ["estado"]),
 "UsuarioAdmin": obj({"id": UUID, "nombre": {"type": "string"}, "rol": ref("Rol"), "estado": {"type": "string", "enum": ["activo", "bloqueado"]}},
                     ["id", "nombre", "rol", "estado"], description="Pantalla 22: sin correo en el listado."),
 "Metricas": obj({"desde": FECHA, "hasta": FECHA,
                  "kpis": arr(obj({"id": {"type": "string", "example": "A-01"}, "nombre": {"type": "string"}, "valor": {"type": ["number", "null"]},
                                   "meta": {"type": "string"}, "cumple": {"type": ["boolean", "null"]}})),
                  "embudo": arr(obj({"paso": {"type": "string"}, "usuarios": {"type": "integer"}}))}, ["kpis", "embudo"]),
 "CuentaIn": obj({"nombre": {"type": "string", "minLength": 2, "maxLength": 120}}),
 "EliminarCuentaIn": obj({"confirmacion_email": {"type": "string", "format": "email"}}, ["confirmacion_email"]),
}

# ---------------------------------------------------------------------------
# Endpoints: (método, ruta, servicio, roles, HU, resumen, entrada, salida(status, schema), errores extra)
# ---------------------------------------------------------------------------
E = [
 ("post", "/auth/registro", "identidad", [], "HU-001", "Registrar cuenta con rol", "RegistroIn", (201, "Usuario"), [409, 422]),
 ("post", "/auth/login", "identidad", [], "HU-002", "Iniciar sesión (cookie httpOnly)", "LoginIn", (200, "Usuario"), [401, 423, 429]),
 ("post", "/auth/logout", "identidad", ["*"], "HU-004", "Cerrar sesión y revocar token", None, (204, None), [401]),
 ("get", "/auth/me", "identidad", ["*"], "HU-002, HU-003", "Usuario autenticado", None, (200, "Usuario"), [401]),
 ("patch", "/cuenta", "identidad", ["*"], "HU-027", "Editar datos de la cuenta", "CuentaIn", (200, "Usuario"), [401, 422]),
 ("delete", "/cuenta", "identidad", ["*"], "HU-027", "Eliminar cuenta (borrado lógico)", "EliminarCuentaIn", (204, None), [401, 422]),

 ("get", "/negocio", "negocio", ["emprendedor"], "HU-005", "Perfil del negocio y paso del onboarding", None, (200, "Negocio"), [401, 403]),
 ("put", "/negocio", "negocio", ["emprendedor"], "HU-005, HU-027", "Guardar perfil (paso 1)", "PerfilNegocioIn", (200, "Negocio"), [422]),
 ("get", "/negocio/productos", "negocio", ["emprendedor"], "HU-006", "Listar catálogo", None, (200, arr(ref("Producto"))), []),
 ("post", "/negocio/productos", "negocio", ["emprendedor"], "HU-006", "Agregar producto (paso 2)", "ProductoIn", (201, "Producto"), [409, 422]),
 ("put", "/negocio/productos/{id}", "negocio", ["emprendedor"], "HU-006", "Editar producto", "ProductoIn", (200, "Producto"), [404, 422]),
 ("delete", "/negocio/productos/{id}", "negocio", ["emprendedor"], "HU-006", "Eliminar producto (lógico)", None, (204, None), [404]),
 ("put", "/negocio/finanzas", "negocio", ["emprendedor"], "HU-007, HU-027", "Guardar capital, presupuesto y objetivo (paso 3)", "FinanzasIn", (200, "FinanzasIn"), [409, 422]),
 ("put", "/negocio/zona", "negocio", ["emprendedor"], "HU-008", "Guardar zona y radio (paso 4)", "ZonaIn", (200, "ZonaIn"), [409, 422]),
 ("post", "/negocio/onboarding/completar", "negocio", ["emprendedor"], "HU-008, HU-009", "Completar onboarding → publica OnboardingCompletado", None,
  (202, obj({"analisis_id": UUID}, ["analisis_id"])), [409, 422]),
 ("post", "/negocio/reanalizar", "negocio", ["emprendedor"], "HU-027", "Regenerar análisis y plan con los datos editados → vuelve a publicar OnboardingCompletado; el plan anterior se archiva", None,
  (202, obj({"analisis_id": UUID}, ["analisis_id"])), [409, 429]),
 ("post", "/negocio/ventas", "negocio", ["emprendedor"], "HU-019", "Registrar venta (cuenta como un pedido del plan aprobado)", "VentaIn", (201, "Seguimiento"), [404, 422]),
 ("get", "/negocio/seguimiento", "negocio", ["emprendedor"], "HU-019", "Avance real contra meta (404 SEG-SIN-PLAN sin plan aprobado)", None, (200, "Seguimiento"), [404]),

 ("get", "/analisis/actual", "inteligencia", ["emprendedor"], "HU-009, HU-010", "Último análisis del negocio", None, (200, "EstadoAnalisis"), [404]),
 ("get", "/analisis/{id}", "inteligencia", ["emprendedor"], "HU-009", "Estado y progreso por etapas (polling)", None, (200, "EstadoAnalisis"), [404]),
 ("post", "/analisis/{id}/reintentar", "inteligencia", ["emprendedor"], "HU-009", "Reintentar análisis fallido", None, (202, "EstadoAnalisis"), [404, 409]),
 ("post", "/analisis/{id}/ampliar", "inteligencia", ["emprendedor"], "HU-009", "Ampliar el radio: crea un análisis nuevo con el mismo snapshot",
  obj({"radio_km": {"type": "number", "minimum": 0.5, "maximum": 10}}, ["radio_km"]), (202, "EstadoAnalisis"), [404, 409, 422]),
 ("get", "/analisis/{id}/competidores", "inteligencia", ["emprendedor"], "HU-010", "Radar de competidores (?amenaza=alta|media|baja)", None, (200, arr(ref("Competidor"))), [404]),
 ("get", "/analisis/{id}/posicionamiento", "inteligencia", ["emprendedor"], "HU-011", "Matriz precio vs calidad percibida", None, (200, "Posicionamiento"), [404]),
 ("get", "/analisis/{id}/diagnostico-4p", "inteligencia", ["emprendedor"], "HU-012", "Diagnóstico 4P con hallazgos", None, (200, "Diagnostico4P"), [404]),
 ("get", "/analisis/{id}/promociones", "inteligencia", ["emprendedor"], "HU-016", "Promociones sugeridas", None, (200, arr(ref("Promocion"))), [404]),
 ("get", "/planes/actual", "inteligencia", ["emprendedor"], "HU-013", "Plan vigente (versión actual)", None, (200, "Plan"), [404]),
 ("post", "/planes", "inteligencia", ["emprendedor"], "HU-013", "Generar el plan de un análisis que no tiene (asíncrono)", "NuevoPlanIn", (202, "Plan"), [404, 409]),
 ("post", "/planes/{id}/aprobar", "inteligencia", ["emprendedor"], "HU-014", "Aprobar plan → publica PlanAprobado", None, (200, "Plan"), [404, 409]),
 ("post", "/planes/{id}/ajustar", "inteligencia", ["emprendedor"], "HU-014", "Ajustar plan con comentario (asíncrono, RN-04)", "AjustePlanIn", (202, "Plan"), [404, 409, 422, 429]),
 ("post", "/planes/{id}/regenerar", "inteligencia", ["emprendedor"], "HU-014", "Regenerar plan (RN-04: 5 por día)", None, (202, "Plan"), [404, 409, 429]),
 ("get", "/planes/{id}/inversion", "inteligencia", ["emprendedor"], "HU-015", "Recomendación de inversión (RN-03)", None, (200, "Inversion"), [404]),
 ("post", "/planes/{id}/acciones", "inteligencia", ["emprendedor"], "HU-016", "Agregar promoción al cronograma",
  obj({"promocion_id": UUID, "semana": {"type": "integer", "minimum": 1, "maximum": 4}}, ["promocion_id"]), (201, "Plan"), [404, 409, 422]),
 ("post", "/planes/{id}/megaprompt", "inteligencia", ["emprendedor"], "HU-017", "Generar megaprompt con plantilla (solo plan aprobado; ?vista_previa=true no guarda)", "MegapromptIn", (201, "Megaprompt"), [404, 409, 422]),
 ("get", "/megaprompts", "inteligencia", ["emprendedor"], "HU-018", "Historial de exportaciones (la más reciente primero)", None, (200, arr(ref("Megaprompt"))), []),

 ("get", "/aliados", "marketplace", ["emprendedor", "aliado", "admin"], "HU-020", "Buscar aliados activos (?categoria=&q=)", None, (200, arr(ref("Aliado"))), [422]),
 ("get", "/aliados/{id}", "marketplace", ["emprendedor", "aliado", "admin"], "HU-020", "Detalle de aliado (incluye «disponible»)", None, (200, "Aliado"), [404]),
 ("post", "/solicitudes", "marketplace", ["emprendedor"], "HU-020", "Solicitar cotización (409 MKT-NO-DISP si el aliado está desactivado; 409 MKT-SIN-NEGOCIO sin onboarding)", "SolicitudIn", (201, "Solicitud"), [404, 409, 422]),
 ("get", "/solicitudes", "marketplace", ["emprendedor", "aliado"], "HU-020, HU-021", "Mis solicitudes (según rol)", None, (200, arr(ref("Solicitud"))), []),
 ("get", "/solicitudes/{id}", "marketplace", ["emprendedor", "aliado"], "HU-021", "Detalle (404 si es de otro: anti-IDOR)", None, (200, "Solicitud"), [404]),
 ("post", "/solicitudes/{id}/respuesta", "marketplace", ["aliado"], "HU-021", "Responder con precio y fecha (pendiente o respondida)", "RespuestaIn", (200, "Solicitud"), [404, 409, 422]),
 ("post", "/solicitudes/{id}/aceptar", "marketplace", ["emprendedor"], "HU-021", "Aceptar la respuesta del aliado", None, (200, "Solicitud"), [404, 409]),
 ("post", "/solicitudes/{id}/cerrar", "marketplace", ["aliado"], "HU-021", "Cerrar trabajo aceptado → calcula comisión (RN-01)", "CierreIn", (200, "Cierre"), [404, 409, 422]),
 ("get", "/aliado/panel", "marketplace", ["aliado"], "HU-021", "KPI del aliado", None, (200, "PanelAliado"), []),
 ("post", "/anuncios", "marketplace", ["aliado"], "HU-022", "Crear anuncio: borrador o en revisión (RN-02)", "AnuncioIn", (201, "Anuncio"), [404, 422]),
 ("post", "/anuncios/{id}/enviar", "marketplace", ["aliado"], "HU-022", "Enviar un borrador a revisión", None, (200, "Anuncio"), [404, 409]),
 ("get", "/anuncios/mios", "marketplace", ["aliado"], "HU-022", "Mis anuncios con métricas", None, (200, arr(ref("Anuncio"))), []),
 ("get", "/anuncios/patrocinados", "marketplace", ["emprendedor", "aliado", "admin"], "HU-023", "Anuncios activos para la zona de mi negocio (máx. 2, RN-02); lista vacía si no hay", None, (200, arr(ref("AnuncioPatrocinado"))), []),
 ("post", "/anuncios/{id}/interacciones", "marketplace", ["emprendedor"], "HU-023", "Registrar impresión o clic", "InteraccionIn", (204, None), [404]),

 ("get", "/admin/anuncios", "marketplace", ["admin"], "HU-024", "Anuncios por estado (?estado=en_revision)", None, (200, arr(ref("Anuncio"))), []),
 ("post", "/admin/anuncios/{id}/aprobar", "marketplace", ["admin"], "HU-024", "Aprobar anuncio", None, (200, "Anuncio"), [404, 409]),
 ("post", "/admin/anuncios/{id}/rechazar", "marketplace", ["admin"], "HU-024", "Rechazar anuncio con motivo", "RechazoIn", (200, "Anuncio"), [404, 409, 422]),
 ("get", "/admin/usuarios", "identidad", ["admin"], "HU-024", "Últimos usuarios (?rol=&limite=)", None, (200, arr(ref("UsuarioAdmin"))), [422]),
 ("patch", "/admin/usuarios/{id}", "identidad", ["admin"], "HU-024", "Activar o bloquear usuario (cierra sus sesiones; 409 si es admin)", "UsuarioEstadoIn", (200, "UsuarioAdmin"), [404, 409]),
 ("get", "/admin/metricas", "telemetria", ["admin"], "HU-025", "KPI y embudo (?desde=&hasta=)", None, (200, "Metricas"), []),
 ("get", "/admin/metricas.csv", "telemetria", ["admin"], "HU-025", "Exportar KPI en CSV", None, (200, {"type": "string"}), []),
]

ERRORES = {400: "Solicitud mal formada", 401: "No autenticado", 403: "Rol sin permiso", 404: "No existe o no es tuyo (anti-IDOR)",
           409: "Conflicto de estado", 410: "Recurso no disponible", 422: "Validación fallida", 423: "Cuenta bloqueada temporalmente",
           429: "Límite alcanzado (rate limit / RN-04)"}

QUERY = {
    ("post", "/planes/{id}/megaprompt"): [{"name": "vista_previa", "in": "query", "required": False, "schema": {"type": "boolean", "default": False},
                                          "description": "true: arma el texto sin guardarlo ni publicar el evento (responde 200)"}],
}

def construir_openapi():
    paths = {}
    for m, ruta, srv, roles, hu, resumen, ent, (st, sal), errs in E:
        op = {"tags": [srv], "summary": resumen, "operationId": f"{m}_{ruta.strip('/').replace('/', '_').replace('{', '').replace('}', '').replace('.', '_').replace('-', '_')}",
              "description": f"**Servicio:** svc-{srv} · **HU:** {hu} · **Roles:** {', '.join(roles) if roles else 'público'}",
              "x-servicio": f"svc-{srv}", "x-hu": hu, "x-roles": roles or ["publico"]}
        if not roles: op["security"] = []
        params = []
        if "{id}" in ruta:
            params.append({"name": "id", "in": "path", "required": True, "schema": UUID})
        params += QUERY.get((m, ruta), [])
        params.append({"name": "X-Correlation-Id", "in": "header", "required": False, "schema": UUID,
                       "description": "Si no se envía, el gateway lo genera y lo propaga a los servicios y eventos."})
        op["parameters"] = params
        if ent:
            op["requestBody"] = {"required": True, "content": {"application/json": {"schema": ref(ent) if isinstance(ent, str) else ent}}}
        resp = {}
        if sal is None:
            resp[str(st)] = {"description": "Sin contenido"}
        else:
            ct = "text/csv" if ruta.endswith(".csv") else "application/json"
            resp[str(st)] = {"description": "OK", "content": {ct: {"schema": ref(sal) if isinstance(sal, str) else sal}}}
        for e in sorted(set(errs + ([401, 403] if roles else []))):
            resp[str(e)] = {"$ref": f"#/components/responses/E{e}"}
        op["responses"] = resp
        paths.setdefault(ruta, {})[m] = op
    return {
        "openapi": "3.1.0",
        "info": {"title": "Rumbo · API Gateway", "version": "1.0.0",
                 "description": "API pública de Rumbo. El gateway valida el JWT (cookie `rumbo_session`), aplica rate limit, "
                                "genera `X-Correlation-Id` y enruta a cada servicio. Los errores siguen RFC 9457."},
        "servers": [{"url": "http://localhost:8000/api/v1", "description": "Local (docker compose)"},
                    {"url": "https://rumbo-gateway.onrender.com/api/v1", "description": "Nube (Render) — referencial"}],
        "security": [{"cookieAuth": []}],
        "tags": [{"name": s, "description": f"Enrutado a svc-{s}"} for s in ["identidad", "negocio", "inteligencia", "marketplace", "telemetria"]],
        "paths": paths,
        "components": {
            "securitySchemes": {"cookieAuth": {"type": "apiKey", "in": "cookie", "name": "rumbo_session",
                                               "description": "JWT RS256 (24 h) en cookie httpOnly, Secure, SameSite=Lax."}},
            "schemas": S,
            "responses": {f"E{c}": {"description": d, "content": {"application/problem+json": {"schema": ref("Problema")}}}
                          for c, d in ERRORES.items()},
        },
    }

# ---------------------------------------------------------------------------
# Eventos
# ---------------------------------------------------------------------------
SOBRE = {
    "event_id": UUID, "type": {"type": "string"}, "version": {"type": "integer", "const": 1},
    "occurred_at": FH, "producer": {"type": "string", "enum": ["gateway", "identidad", "negocio", "inteligencia", "marketplace"]},
    "correlation_id": UUID, "user_id": {"type": ["string", "null"], "format": "uuid"},
}

EV = [
 # (tipo, stream, productor, consumidores, HU, data)
 ("UsuarioRegistrado", "rumbo.identidad", "identidad", ["negocio", "marketplace", "telemetria"], "HU-001",
  obj({"usuario_id": UUID, "rol": {"type": "string", "enum": ["emprendedor", "aliado"]}, "nombre": {"type": "string"}}, ["usuario_id", "rol", "nombre"])),
 ("SesionIniciada", "rumbo.identidad", "identidad", ["telemetria"], "HU-002",
  obj({"usuario_id": UUID, "rol": {"type": "string"}}, ["usuario_id", "rol"])),
 ("LoginFallido", "rumbo.identidad", "identidad", ["telemetria"], "HU-002",
  obj({"bloqueo_aplicado": {"type": "boolean"}}, ["bloqueo_aplicado"], description="Sin email (RNF-09).")),
 ("UsuarioEliminado", "rumbo.identidad", "identidad", ["negocio", "inteligencia", "marketplace", "telemetria"], "HU-027",
  obj({"usuario_id": UUID}, ["usuario_id"])),
 ("UsuarioEstadoCambiado", "rumbo.identidad", "identidad", ["marketplace", "telemetria"], "HU-024",
  obj({"usuario_id": UUID, "rol": {"type": "string", "enum": ["emprendedor", "aliado"]}, "estado": {"type": "string", "enum": ["activo", "bloqueado"]}},
      ["usuario_id", "rol", "estado"], description="El admin activó o desactivó una cuenta. svc-marketplace oculta al aliado desactivado.")),
 ("OnboardingPasoCompletado", "rumbo.negocio", "negocio", ["telemetria"], "HU-005..008",
  obj({"negocio_id": UUID, "paso": {"type": "integer", "minimum": 1, "maximum": 4}}, ["negocio_id", "paso"])),
 ("OnboardingCompletado", "rumbo.negocio", "negocio", ["inteligencia", "marketplace", "telemetria"], "HU-008, HU-009, HU-020",
  obj({"negocio_id": UUID, "analisis_id": UUID,
       "snapshot": obj({"nombre": {"type": "string"}, "rubro": {"type": "string"}, "distrito": {"type": "string"},
                        "antiguedad": {"type": "string"}, "canales": arr({"type": "string"}),
                        "productos": arr(obj({"nombre": {"type": "string"}, "costo": SOLES, "precio": SOLES})),
                        "capital": SOLES, "presupuesto_mensual": SOLES, "objetivo": {"type": "string"},
                        "zona": obj({"lat": {"type": ["number", "null"]}, "lng": {"type": ["number", "null"]},
                                     "radio_km": {"type": "number"}, "centro_lat": {"type": "number"}, "centro_lng": {"type": "number"}, "distrito_respaldo": {"type": ["string", "null"]}}, ["radio_km"])},
                       ["rubro", "productos", "capital", "presupuesto_mensual", "objetivo", "zona"],
                       description="Event-carried state transfer: inteligencia no consulta a negocio.")},
      ["negocio_id", "analisis_id", "snapshot"])),
 ("NegocioActualizado", "rumbo.negocio", "negocio", ["inteligencia", "telemetria"], "HU-027",
  obj({"negocio_id": UUID, "campos": arr({"type": "string"})}, ["negocio_id", "campos"])),
 ("VentaRegistrada", "rumbo.negocio", "negocio", ["telemetria"], "HU-019",
  obj({"negocio_id": UUID, "plan_id": {"type": ["string", "null"], "format": "uuid"}, "monto": SOLES, "avance_pct": {"type": "number"}},
      ["negocio_id", "monto", "avance_pct"])),
 ("AnalisisCompletado", "rumbo.inteligencia", "inteligencia", ["telemetria"], "HU-009..012",
  obj({"analisis_id": UUID, "negocio_id": UUID, "competidores": {"type": "integer"}, "fuente": {"type": "string", "enum": ["maps_grounding", "dataset_semilla"]},
       "duracion_ms": {"type": "integer"}}, ["analisis_id", "negocio_id", "competidores", "fuente", "duracion_ms"])),
 ("AnalisisFallido", "rumbo.inteligencia", "inteligencia", ["telemetria"], "HU-009",
  obj({"analisis_id": UUID, "error_codigo": {"type": "string"}}, ["analisis_id", "error_codigo"])),
 ("PlanGenerado", "rumbo.inteligencia", "inteligencia", ["telemetria"], "HU-013, HU-014",
  obj({"plan_id": UUID, "negocio_id": UUID, "version": {"type": "integer"}, "origen": {"type": "string", "enum": ["generado", "ajustado", "regenerado"]}},
      ["plan_id", "negocio_id", "version", "origen"])),
 ("PlanAprobado", "rumbo.inteligencia", "inteligencia", ["negocio", "telemetria"], "HU-014, HU-019",
  obj({"plan_id": UUID, "negocio_id": UUID, "pedidos_meta": {"type": "integer"}, "inicio": FECHA, "fin": FECHA, "inversion_total": SOLES,
       "inversion_por_semana": arr(SOLES) | {"minItems": 4, "maxItems": 4, "description": "Desde la Iteración 4A"},
       "estrategia_principal": {"type": ["string", "null"], "description": "Desde la Iteración 4A: texto de la sugerencia de refuerzo"}},
      ["plan_id", "negocio_id", "pedidos_meta", "inicio", "fin", "inversion_total"])),
 ("MegapromptExportado", "rumbo.inteligencia", "inteligencia", ["telemetria"], "HU-017",
  obj({"plan_id": UUID, "ia_destino": {"type": "string"}, "palabras": {"type": "integer"}}, ["plan_id", "ia_destino", "palabras"])),
 ("LlamadaIARealizada", "rumbo.inteligencia", "inteligencia", ["telemetria"], "HU-009..017",
  obj({"tipo": {"type": "string"}, "modelo": {"type": "string"}, "tokens_in": {"type": "integer"}, "tokens_out": {"type": "integer"},
       "duracion_ms": {"type": "integer"}, "exito": {"type": "boolean"}}, ["tipo", "modelo", "duracion_ms", "exito"])),
 ("CotizacionSolicitada", "rumbo.marketplace", "marketplace", ["telemetria"], "HU-020",
  obj({"solicitud_id": UUID, "aliado_id": UUID, "negocio_id": UUID}, ["solicitud_id", "aliado_id", "negocio_id"])),
 ("TrabajoCerrado", "rumbo.marketplace", "marketplace", ["telemetria"], "HU-021",
  obj({"trabajo_id": UUID, "aliado_id": UUID, "monto": SOLES, "comision_pct": {"type": "number"}, "comision_monto": SOLES},
      ["trabajo_id", "aliado_id", "monto", "comision_pct", "comision_monto"])),
 ("AnuncioRevisado", "rumbo.marketplace", "marketplace", ["telemetria"], "HU-022, HU-024",
  obj({"anuncio_id": UUID, "resultado": {"type": "string", "enum": ["enviado", "aprobado", "rechazado"]}}, ["anuncio_id", "resultado"])),
 ("AnuncioInteraccion", "rumbo.marketplace", "marketplace", ["telemetria"], "HU-023",
  obj({"anuncio_id": UUID, "tipo": {"type": "string", "enum": ["impresion", "clic"]}}, ["anuncio_id", "tipo"])),
 ("RequestCompletado", "rumbo.gateway", "gateway", ["telemetria"], "HU-025 (A-09, A-11)",
  obj({"servicio": {"type": "string"}, "metodo": {"type": "string"}, "ruta_plantilla": {"type": "string"}, "status": {"type": "integer"},
       "duracion_ms": {"type": "integer"}, "es_ruta_ia": {"type": "boolean"}},
      ["servicio", "metodo", "ruta_plantilla", "status", "duracion_ms", "es_ruta_ia"])),
]

def esquema_evento(tipo, prod, data):
    props = dict(SOBRE)
    props["type"] = {"const": tipo}
    props["producer"] = {"const": prod}
    props["data"] = data
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": f"https://rumbo.pe/contracts/eventos/{tipo}.v1.json",
            "title": tipo, "type": "object", "additionalProperties": False, "properties": props,
            "required": ["event_id", "type", "version", "occurred_at", "producer", "correlation_id", "data"]}

def catalogo():
    filas = "\n".join(f"| `{t}` | `{s}` | svc-{p} | {', '.join('svc-'+c for c in cs)} | {hu} |" for t, s, p, cs, hu, _ in EV)
    return f"""# Catálogo de eventos v1

Broker: **Redis Streams (Upstash)** — un stream por servicio productor, un *consumer group* por servicio consumidor.

## Sobre (envelope) común
| Campo | Tipo | Descripción |
|---|---|---|
| `event_id` | uuid | Identificador único. Los consumidores lo guardan en `eventos_procesados` para ser **idempotentes** |
| `type` | string | Nombre del evento en pasado (`PlanAprobado`) |
| `version` | int | Versión del contrato (1). Un cambio incompatible crea `version: 2` y convive con la anterior |
| `occurred_at` | date-time | Momento en que ocurrió, en UTC |
| `producer` | string | Servicio que lo publica |
| `correlation_id` | uuid | Viene del request original: permite seguir un flujo completo en los logs |
| `user_id` | uuid \\| null | Usuario que originó la acción |
| `data` | object | Contenido específico (ver cada `.schema.json`) |

## Eventos
| Evento | Stream | Publica | Consumen | HU |
|---|---|---|---|---|
{filas}

## Reglas de entrega
1. **Publicación:** después del `COMMIT` de la transacción local (`XADD`). Si falla la publicación, se reintenta 3 veces con espera exponencial y se registra el error.
2. **Consumo:** `XREADGROUP` con `BLOCK 30000` (30 s) para cuidar la cuota de comandos del plan gratuito. Se confirma con `XACK` solo después de procesar.
3. **Idempotencia:** antes de procesar, el consumidor inserta `event_id` en su tabla `eventos_procesados`; si ya existe, descarta el evento.
4. **Fallos:** tras 5 intentos fallidos, el evento pasa al stream `rumbo.dlq` (dead-letter) y se alerta en el panel admin.
5. **Privacidad:** ningún evento lleva email, teléfono ni contraseñas (RNF-09). `LoginFallido` no incluye el email.
6. **Retención:** cada stream se recorta con `MAXLEN ~ 10000` para no exceder los 256 MB del plan gratuito.
"""

if __name__ == "__main__":
    os.makedirs(os.path.join(RAIZ, "openapi"), exist_ok=True)
    os.makedirs(os.path.join(RAIZ, "eventos"), exist_ok=True)
    with open(os.path.join(RAIZ, "openapi", "gateway-v1.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(construir_openapi(), f, allow_unicode=True, sort_keys=False, width=140)
    for t, s, p, cs, hu, data in EV:
        with open(os.path.join(RAIZ, "eventos", f"{t}.schema.json"), "w", encoding="utf-8") as f:
            json.dump(esquema_evento(t, p, data), f, ensure_ascii=False, indent=2)
    with open(os.path.join(RAIZ, "eventos", "catalogo.md"), "w", encoding="utf-8") as f:
        f.write(catalogo())
    print("endpoints:", len(E), "eventos:", len(EV))
