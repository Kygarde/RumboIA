# -*- coding: utf-8 -*-
"""Fuente única del backlog de Rumbo (Iteración 1A).
Genera docs/02_BACKLOG_HU.md y la Matriz de Trazabilidad de docs/03_METRICAS_Y_TRAZABILIDAD.md.
Las columnas de BD y endpoints se completan en la Iteración 1B."""

EPICAS = {
    "EP-01": "Acceso y cuentas",
    "EP-02": "Onboarding del negocio",
    "EP-03": "Diagnóstico competitivo",
    "EP-04": "Plan estratégico automatizado",
    "EP-05": "Exportación a otras IA",
    "EP-06": "Seguimiento de resultados",
    "EP-07": "Marketplace y monetización",
    "EP-08": "Administración y telemetría",
    "EP-09": "Experiencia transversal",
}

# Cada HU: id, epica, rol, accion, beneficio, gherkin[(titulo, dado, cuando, entonces)],
#          moscow, sp, iteracion, pantallas, metricas, responsable
HU = []
def hu(id, ep, rol, accion, beneficio, g, moscow, sp, it, pantallas, metricas, resp):
    HU.append(dict(id=id, ep=ep, rol=rol, accion=accion, beneficio=beneficio, g=g, moscow=moscow,
                   sp=sp, it=it, pantallas=pantallas, metricas=metricas, resp=resp))

# ---------------------------------------------------------------- EP-01
hu("HU-001", "EP-01", "visitante", "registrarme eligiendo si soy emprendedor o aliado",
   "acceder a las funciones que corresponden a mi tipo de cuenta",
   [("Registro exitoso", "que estoy en la pantalla de registro", "elijo «Soy emprendedor», completo nombre, correo y una contraseña válida y acepto los términos", "se crea mi cuenta con rol emprendedor y entro al paso 1 del onboarding"),
    ("Correo duplicado", "que ya existe una cuenta con mi correo", "envío el formulario", "veo «Este correo ya está registrado» y no se crea otra cuenta"),
    ("Contraseña débil", "que escribo una contraseña de menos de 8 caracteres o sin números", "intento crear la cuenta", "el botón queda deshabilitado y veo la regla de contraseña que falta")],
   "Must", 3, "2", ["02_registro"], ["A-01", "A-15"], "Giancarlo Aguirre")

hu("HU-002", "EP-01", "usuario registrado", "iniciar sesión con correo y contraseña",
   "entrar a mi panel de forma segura",
   [("Login correcto", "que tengo una cuenta activa", "ingreso correo y contraseña correctos", "entro a mi panel según mi rol (emprendedor, aliado o admin)"),
    ("Credenciales inválidas", "que escribo una contraseña incorrecta", "pulso «Ingresar»", "veo «Correo o contraseña incorrectos» sin revelar cuál de los dos falló"),
    ("Bloqueo por intentos", "que fallé 5 veces seguidas en 15 minutos", "intento otra vez", "el sistema bloquea el acceso 15 minutos y registra el evento de seguridad")],
   "Must", 3, "2", ["03_login"], ["A-09", "A-11"], "Giancarlo Aguirre")

hu("HU-003", "EP-01", "usuario", "que el sistema restrinja cada pantalla y endpoint según mi rol",
   "que nadie vea ni modifique datos que no le corresponden",
   [("Acceso permitido", "que soy emprendedor autenticado", "abro mi plan estratégico", "veo solo los datos de mi negocio"),
    ("Acceso a recurso ajeno (IDOR)", "que soy emprendedor autenticado", "pido por URL o API el plan de otro negocio", "recibo 404 y se registra el intento"),
    ("Rol insuficiente", "que soy aliado", "intento abrir el panel de administración", "recibo 403 y se me redirige a mi panel")],
   "Must", 5, "2", ["09_dashboard_emprendedor", "20_panel_aliado", "22_panel_admin"], ["A-11"], "Giancarlo Aguirre")

hu("HU-004", "EP-01", "usuario", "cerrar sesión",
   "proteger mi cuenta en equipos compartidos",
   [("Cierre exitoso", "que tengo sesión activa", "pulso «Cerrar sesión» en el menú del avatar", "mi sesión se invalida y vuelvo a 03_login"),
    ("Token revocado", "que cerré sesión", "reutilizo la cookie anterior en otra pestaña", "el servidor responde 401"),
    ("Sesión expirada", "que pasaron más de 24 h sin actividad", "intento navegar", "se me pide iniciar sesión de nuevo con el mensaje «Tu sesión expiró»")],
   "Should", 1, "2", ["09_dashboard_emprendedor", "03_login"], [], "Giancarlo Aguirre")

# ---------------------------------------------------------------- EP-02
hu("HU-005", "EP-02", "emprendedor", "registrar el perfil de mi negocio (nombre, rubro, distrito, antigüedad y canales de venta)",
   "que el análisis parta de mi realidad",
   [("Perfil completo", "que estoy en el paso 1 del onboarding", "lleno todos los campos y pulso «Continuar»", "se guarda el perfil y avanzo al paso 2"),
    ("Campos obligatorios", "que dejo vacío el nombre o el distrito", "pulso «Continuar»", "veo el campo marcado en rojo con «Este dato es obligatorio» y no avanzo"),
    ("Retomar onboarding", "que cerré el navegador en el paso 1", "vuelvo a iniciar sesión", "regreso al paso 1 con los datos que ya había guardado")],
   "Must", 3, "3A", ["04_onboarding_perfil_negocio", "24_estado_vacio_sin_plan"], ["A-01", "A-02"], "César Dionicio")

hu("HU-006", "EP-02", "emprendedor", "cargar mi catálogo con costo, precio y foto de cada producto",
   "conocer mi margen y que se analice mi producto y precio",
   [("Agregar productos", "que estoy en el paso 2", "agrego un producto con costo S/ 38 y precio S/ 65", "veo el margen calculado de 42% en verde"),
    ("Precio menor al costo", "que el precio es menor que el costo", "guardo el producto", "veo el margen en rojo y la advertencia «Estás vendiendo a pérdida»"),
    ("Catálogo vacío", "que no agregué ningún producto", "pulso «Continuar»", "veo «Agrega al menos 1 producto» y no avanzo")],
   "Must", 5, "3A", ["05_onboarding_catalogo"], ["A-01"], "César Dionicio")

hu("HU-007", "EP-02", "emprendedor", "declarar mi capital disponible, mi presupuesto mensual de marketing y mi objetivo",
   "recibir recomendaciones de inversión realistas para mi bolsillo",
   [("Datos válidos", "que estoy en el paso 3", "indico capital S/ 1,500, presupuesto S/ 300 y objetivo «Mis primeras ventas»", "se guardan y avanzo al paso 4"),
    ("Presupuesto mayor al capital", "que el presupuesto supera el capital", "pulso «Continuar»", "veo «El presupuesto no puede superar tu capital» y no avanzo"),
    ("Montos inválidos", "que escribo un monto negativo o con letras", "salgo del campo", "el campo se marca en rojo con «Ingresa un monto válido en soles»")],
   "Must", 2, "3A", ["06_onboarding_capital_metas"], ["A-01"], "César Dionicio")

hu("HU-008", "EP-02", "emprendedor", "definir en un mapa mi zona y el radio de búsqueda de competencia",
   "que el análisis compare mi negocio solo con competidores cercanos",
   [("Zona definida", "que estoy en el paso 4", "ubico mi pin, elijo radio de 2 km y pulso «Generar mi plan»", "se guarda la zona y empieza el análisis"),
    ("Radio fuera de rango", "que intento un radio menor a 0.5 km o mayor a 10 km", "muevo el control", "el control se limita al rango permitido"),
    ("Mapa no disponible", "que el servicio de mapas no responde", "abro el paso 4", "puedo escribir mi distrito como alternativa y el análisis usa su centro")],
   "Must", 3, "3A", ["07_onboarding_competencia_zona"], ["A-01", "A-02"], "César Dionicio")

# ---------------------------------------------------------------- EP-03
hu("HU-009", "EP-03", "emprendedor", "que el sistema escanee la competencia cercana y me muestre el progreso por etapas",
   "saber que el análisis avanza y cuánto falta",
   [("Escaneo exitoso", "que terminé el onboarding", "se inicia el análisis", "veo las etapas con checks y al final se guardan los competidores encontrados"),
    ("Sin competidores", "que no hay negocios del rubro en el radio", "termina el escaneo", "veo «No encontramos competidores en 2 km» y la opción de ampliar el radio"),
    ("Fallo de servicio externo", "que la fuente de datos falla", "corre el escaneo", "veo 25_estado_error con «Reintentar» y mis datos del onboarding siguen guardados")],
   "Must", 8, "3B", ["08_analisis_en_progreso", "25_estado_error"], ["A-02", "A-10", "A-12"], "Giancarlo Aguirre")

hu("HU-010", "EP-03", "emprendedor", "ver un radar de competidores clasificados por nivel de amenaza",
   "saber contra quién compito directamente",
   [("Radar con datos", "que el escaneo encontró 14 competidores", "abro «Radar»", "veo el mapa con pines rojo, ámbar y verde y la lista con distancia, precio promedio y calificación"),
    ("Filtro por amenaza", "que estoy en el radar", "elijo «Amenaza alta»", "solo veo los competidores de amenaza alta en el mapa y la lista"),
    ("Sin análisis previo", "que aún no tengo análisis", "abro «Radar»", "veo 24_estado_vacio_sin_plan con el botón «Empezar ahora»")],
   "Must", 5, "3B", ["10_radar_competencia", "24_estado_vacio_sin_plan"], [], "César Dionicio")

hu("HU-011", "EP-03", "emprendedor", "ver mi posición en una matriz de precio contra calidad percibida",
   "entender si soy gama alta, media o baja frente a mi zona",
   [("Mapa de posicionamiento", "que existe un análisis", "abro «Posicionamiento»", "veo la matriz con los competidores en gris, mi punto «Tú» en terracota y el cuadrante en el que estoy"),
    ("Lectura de la IA", "que veo la matriz", "reviso la tarjeta «Lectura de tu posición»", "leo una explicación de 2 o 3 frases basada en mis precios y en los de la zona"),
    ("Datos insuficientes", "que hay menos de 3 competidores con precio", "abro la vista", "veo un aviso de que el posicionamiento es referencial y por qué")],
   "Must", 5, "3B", ["11_mapa_posicionamiento"], [], "Ernesto Salazar")

hu("HU-012", "EP-03", "emprendedor", "recibir un diagnóstico de Producto, Precio, Plaza y Promoción con puntaje y hallazgos",
   "saber qué parte de mi negocio mejorar primero",
   [("Diagnóstico 4P", "que existe un análisis", "abro «Análisis 4P»", "veo 4 tarjetas con puntaje sobre 10 y al menos 1 hallazgo por P"),
    ("Hallazgos con evidencia", "que veo un hallazgo de precio", "lo leo", "el hallazgo cita el dato comparado (por ejemplo, «20% por debajo del promedio»)"),
    ("Respuesta inválida de la IA", "que la IA devuelve un formato inválido", "se genera el diagnóstico", "el sistema reintenta 1 vez y, si vuelve a fallar, muestra 25_estado_error y registra el fallo")],
   "Must", 5, "3B", ["12_analisis_4p", "25_estado_error"], ["A-10", "A-12"], "Ernesto Salazar")

# ---------------------------------------------------------------- EP-04
hu("HU-013", "EP-04", "emprendedor", "obtener un plan estratégico con objetivo, estrategias por P y cronograma de 4 semanas",
   "saber qué hacer cada semana sin saber de marketing",
   [("Plan generado", "que tengo diagnóstico 4P", "abro «Plan estratégico»", "veo el objetivo, 3 estrategias con su P, el cronograma y el estado «Borrador»"),
    ("Coherencia con el capital", "que mi presupuesto es S/ 300", "se genera el plan", "ninguna acción del plan supera el presupuesto declarado"),
    ("Timeout de la IA", "que la IA tarda más de 60 s", "se genera el plan", "veo el mensaje de demora con la opción de recibir un aviso y el proceso sigue en segundo plano")],
   "Must", 8, "3C", ["13_plan_estrategico"], ["A-02", "A-10"], "Ernesto Salazar")

hu("HU-014", "EP-04", "emprendedor", "aprobar, ajustar o regenerar el plan respondiendo «¿Te parece este plan?»",
   "que el plan se adapte a lo que realmente puedo hacer",
   [("Aprobar", "que veo un plan en borrador", "pulso «Sí, aprobar plan»", "el estado cambia a «Aprobado» y se habilita «Exportar megaprompt»"),
    ("Ajustar", "que abro «Ajustar» y escribo «Prefiero ferias, no delivery»", "pulso «Aplicar cambios»", "se genera una nueva versión que reemplaza delivery por ferias y se guarda la versión anterior"),
    ("Límite de regeneraciones", "que ya regeneré 5 veces hoy", "pulso «Regenerar»", "veo «Llegaste al límite diario de regeneraciones» y el botón se deshabilita")],
   "Must", 5, "3C", ["13_plan_estrategico", "14_ajuste_plan"], ["A-03", "A-04"], "Ernesto Salazar")

hu("HU-015", "EP-04", "emprendedor", "ver cuánto invertir este mes, cómo repartirlo por canal y el retorno estimado",
   "invertir con criterio según mi capital",
   [("Recomendación", "que tengo un plan", "abro «Inversión»", "veo el monto total, el % de mi capital, la distribución por canal y un rango de retorno"),
    ("Tope por capital", "que mi capital es S/ 500", "se calcula la recomendación", "el monto sugerido no supera el porcentaje máximo de capital definido por regla de negocio"),
    ("Aviso de estimación", "que veo el retorno estimado", "reviso la tarjeta", "veo el aviso «Estimación referencial. Ajusta según tus resultados reales»")],
   "Must", 3, "3C", ["15_recomendacion_inversion"], [], "Ernesto Salazar")

hu("HU-016", "EP-04", "emprendedor", "recibir promociones concretas basadas en la competencia y en reseñas públicas",
   "atraer clientes que mi competencia no está atendiendo",
   [("Promociones sugeridas", "que existe un análisis", "abro «Promociones»", "veo al menos 3 promociones con su porqué y costo estimado"),
    ("Agregar al plan", "que veo una promoción", "pulso «Agregar al plan»", "la promoción aparece como acción en el cronograma"),
    ("Sin reseñas disponibles", "que no hay reseñas en la zona", "se generan las promociones", "se basan solo en precios y catálogo y se indica que no hubo reseñas")],
   "Should", 5, "3C", ["16_promociones_sugeridas"], [], "Ernesto Salazar")

# ---------------------------------------------------------------- EP-05
hu("HU-017", "EP-05", "emprendedor", "exportar mi plan aprobado como un megaprompt estructurado en 8 secciones",
   "usarlo como insumo en otra IA para crear contenido o un plan de acción",
   [("Exportar y copiar", "que mi plan está aprobado", "elijo IA «Genérico», marco las 5 secciones, elijo una tarea y pulso «Generar megaprompt»", "veo la vista previa con las 8 secciones y puedo copiarla al portapapeles o descargarla como .md"),
    ("Sin datos personales", "que se genera el megaprompt", "reviso el texto", "no aparecen el nombre del titular, el correo, el teléfono ni la dirección exacta"),
    ("Plan no aprobado", "que mi plan sigue en borrador", "intento abrir la exportación", "el botón está deshabilitado con el aviso «Aprueba tu plan para exportarlo»")],
   "Must", 5, "4A", ["13_plan_estrategico", "26_exportar_plan_megaprompt"], ["A-05"], "Ernesto Salazar")

hu("HU-018", "EP-05", "emprendedor", "ver mis exportaciones anteriores",
   "reutilizar un megaprompt sin generarlo de nuevo",
   [("Historial", "que exporté 3 veces", "pulso «Ver exportaciones anteriores»", "veo la fecha, la IA de destino y la tarea de cada exportación"),
    ("Reutilizar", "que veo una exportación", "pulso «Copiar»", "se copia el texto guardado"),
    ("Sin historial", "que nunca exporté", "abro el historial", "veo «Aún no exportaste ningún plan»")],
   "Could", 2, "4A", ["26_exportar_plan_megaprompt"], ["A-05"], "Ernesto Salazar")

# ---------------------------------------------------------------- EP-06
hu("HU-019", "EP-06", "emprendedor", "registrar mis ventas y compararlas con la meta del plan",
   "saber si el plan está funcionando y cuándo reajustarlo",
   [("Registrar venta", "que tengo un plan aprobado", "registro una venta de S/ 65", "se actualizan los KPI de pedidos y ventas y el gráfico de real contra meta"),
    ("Sugerencia de reajuste", "que voy por debajo del 70% de la meta en la semana 3", "abro «Métricas»", "veo una sugerencia de refuerzo con un botón para ajustar el plan"),
    ("Monto inválido", "que ingreso S/ 0 o un valor negativo", "pulso «Guardar»", "veo «Ingresa un monto mayor a 0»")],
   "Should", 5, "4A", ["19_seguimiento_metricas"], ["A-16"], "César Dionicio")

# ---------------------------------------------------------------- EP-07
hu("HU-020", "EP-07", "emprendedor", "buscar aliados por categoría y pedirles una cotización",
   "conseguir servicios (fotos, empaques, delivery) para ejecutar mi plan",
   [("Solicitar cotización", "que estoy en «Aliados»", "elijo «Estudio Lumen» y envío la solicitud con detalle, fecha y presupuesto", "el aliado la recibe como «Pendiente» y yo veo la confirmación"),
    ("Validación", "que dejo vacío «¿Qué necesitas?»", "pulso «Enviar solicitud»", "veo «Describe lo que necesitas» y no se envía"),
    ("Aliado inactivo", "que el aliado fue desactivado", "intento solicitarle", "veo «Este aliado no está disponible» y sugerencias de la misma categoría")],
   "Should", 5, "4B", ["17_marketplace_aliados", "18_solicitud_cotizacion"], ["A-06"], "César Dionicio")

hu("HU-021", "EP-07", "aliado", "gestionar mis solicitudes y marcar trabajos cerrados con su monto",
   "atender clientes nuevos y que la plataforma calcule su comisión",
   [("Cerrar trabajo", "que tengo una solicitud aceptada", "la marco como «Cerrado» con monto S/ 150", "se registra el trabajo y se calcula la comisión según el porcentaje vigente"),
    ("Responder solicitud", "que tengo una solicitud «Pendiente»", "pulso «Responder» y envío precio y fecha", "el emprendedor ve la respuesta en su panel"),
    ("Solicitud ajena", "que soy aliado", "intento abrir una solicitud dirigida a otro aliado", "recibo 404")],
   "Should", 5, "4B", ["20_panel_aliado"], ["A-07"], "Giancarlo Aguirre")

hu("HU-022", "EP-07", "aliado", "crear un anuncio patrocinado con público, duración y presupuesto",
   "aparecer ante emprendedores que necesitan mi servicio",
   [("Crear anuncio", "que estoy en «Anuncios»", "completo título, público, 7 días y S/ 50 y pulso «Pagar y publicar»", "el anuncio queda «En revisión» hasta que el admin lo apruebe"),
    ("Vista previa", "que escribo el título", "miro la columna derecha", "veo la tarjeta tal como se mostrará con la etiqueta «Patrocinado»"),
    ("Presupuesto bajo el mínimo", "que pongo un presupuesto menor al mínimo vigente", "intento publicar", "veo el mínimo permitido y no se crea el anuncio")],
   "Could", 5, "4B", ["21_crear_anuncio"], ["A-08"], "Giancarlo Aguirre")

hu("HU-023", "EP-07", "emprendedor", "ver anuncios patrocinados relevantes, claramente etiquetados",
   "descubrir servicios útiles sin confundirlos con recomendaciones del análisis",
   [("Anuncio visible", "que hay un anuncio aprobado para mi rubro y zona", "abro el dashboard o «Aliados»", "veo la tarjeta con la etiqueta «Patrocinado»"),
    ("Registro de interacción", "que veo un anuncio", "hago clic en «Ver aliado»", "se registran la impresión y el clic para el CTR"),
    ("Sin anuncios", "que no hay anuncios activos", "abro el dashboard", "el espacio no se muestra y no queda un hueco vacío")],
   "Could", 3, "4B", ["09_dashboard_emprendedor", "17_marketplace_aliados"], ["A-08"], "César Dionicio")

# ---------------------------------------------------------------- EP-08
hu("HU-024", "EP-08", "administrador", "aprobar o rechazar anuncios y activar o desactivar usuarios",
   "mantener la calidad y la seguridad de la plataforma",
   [("Aprobar anuncio", "que hay un anuncio «En revisión»", "pulso «Aprobar»", "el anuncio pasa a «Activo» y el aliado recibe una notificación"),
    ("Rechazar con motivo", "que pulso «Rechazar»", "no escribo motivo", "se me exige un motivo antes de confirmar"),
    ("Acceso no admin", "que soy emprendedor", "llamo al endpoint de aprobación", "recibo 403")],
   "Should", 3, "4B", ["22_panel_admin"], [], "Giancarlo Aguirre")

hu("HU-025", "EP-08", "administrador", "ver un panel de métricas de producto y técnicas con datos reales",
   "demostrar el funcionamiento del sistema y tomar decisiones",
   [("Panel con datos", "que hay eventos registrados", "abro el panel admin", "veo el embudo, los KPI y la salud técnica calculados desde la tabla de eventos"),
    ("Exportar métricas", "que estoy en el panel", "pulso «Exportar CSV»", "descargo los KPI del período elegido"),
    ("Sin eventos", "que el sistema es nuevo", "abro el panel", "los KPI muestran 0 y el texto «Sin datos aún», sin errores")],
   "Must", 5, "2", ["22_panel_admin"], ["A-01", "A-02", "A-03", "A-05", "A-09", "A-11"], "Giancarlo Aguirre")

# ---------------------------------------------------------------- EP-09
hu("HU-026", "EP-09", "usuario", "ver estados vacíos y de error claros, con una salida en cada caso",
   "no quedarme bloqueado cuando falta información o algo falla",
   [("Estado vacío", "que no tengo plan", "abro cualquier vista del análisis", "veo 24_estado_vacio_sin_plan con mi progreso y «Empezar ahora»"),
    ("Error controlado", "que falla un servicio", "ocurre el error", "veo 25_estado_error con un código y «Reintentar», sin detalles técnicos internos"),
    ("Error 404", "que abro una URL inexistente", "carga la página", "veo un mensaje amable con el enlace «Volver al inicio»")],
   "Must", 2, "5", ["24_estado_vacio_sin_plan", "25_estado_error"], ["A-11"], "César Dionicio")

hu("HU-027", "EP-09", "usuario", "editar los datos de mi cuenta y de mi negocio y poder eliminar mi cuenta",
   "mantener mi información al día y ejercer mis derechos sobre mis datos",
   [("Editar negocio", "que estoy en Configuración › Mi negocio", "cambio el capital y pulso «Guardar cambios»", "se guardan y se sugiere regenerar el plan"),
    ("Eliminar cuenta", "que pulso «Eliminar cuenta»", "confirmo escribiendo mi correo", "la cuenta pasa a borrado lógico y cierro sesión"),
    ("Confirmación incorrecta", "que escribo mal el correo de confirmación", "confirmo", "no se elimina nada y veo «El correo no coincide»")],
   "Should", 3, "5", ["23_configuracion_cuenta"], [], "César Dionicio")

HU_FUERA = [
    ("Generación automática de reels y contenido para redes", "Lo cubre otro equipo (indicación del profesor). Rumbo entrega el megaprompt como insumo."),
    ("Rubros distintos a repostería", "Ampliación futura. El MVP se valida con un solo rubro."),
    ("Recuperación de contraseña por correo", "Requiere un servicio de correo y una pantalla nueva. Pasa a una fase posterior si se aprueba."),
    ("Pasarela de pago real para anuncios y comisiones", "En el MVP, el pago se simula y los montos se registran en BD."),
]

# Estado de cada HU (Pendiente / En progreso / En QA / Aprobada)
ESTADO = {h: "Aprobada" for h in ("HU-001", "HU-002", "HU-003", "HU-004", "HU-025", "HU-005", "HU-006", "HU-007", "HU-008",
                                   "HU-009", "HU-010", "HU-011", "HU-012", "HU-013", "HU-014", "HU-015", "HU-016",
                                   "HU-017", "HU-018", "HU-019", "HU-020", "HU-021", "HU-022", "HU-023", "HU-024")}
ESTADO.update({"HU-026": "Aprobada", "HU-027": "Aprobada"})
