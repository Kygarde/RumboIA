# -*- coding: utf-8 -*-
"""
Generador de los paquetes de prompts UX/UI v1 (Iteración 0) del proyecto RUMBO.

Crea, junto a este script (carpeta padre ../):
  - UX_UI_Prompts_Gemini.zip
  - UX_UI_Prompts_ChatGPT.zip

Solo usa la librería estándar (zipfile). Codificación UTF-8.
Uso:  python generar_zips_uxui.py
"""
import os
import zipfile

APP = "Rumbo"
TAGLINE = "Tu plan de marketing, listo en minutos"
NEGOCIO = "Dulce Mía Repostería"

# ---------------------------------------------------------------------------
# GUÍA DE ESTILO MAESTRA (fuente única para ambos paquetes)
# ---------------------------------------------------------------------------
PALETA = [
    ("Primario · Índigo Rumbo", "#2D2A6E", "Sidebar, encabezados, botones primarios (texto blanco, contraste 12.6:1)"),
    ("Acento · Terracota", "#C2410C", "CTA principal y resaltados clave (texto blanco, contraste 5.2:1)"),
    ("Éxito · Menta oscuro", "#1F8A70", "Indicadores positivos, oportunidades, metas cumplidas"),
    ("Advertencia · Ámbar", "#F5A524", "Alertas medias, competencia moderada (texto oscuro encima)"),
    ("Error · Rojo", "#D93A3F", "Errores, competencia fuerte en el radar"),
    ("Fondo · Crema", "#F7F6F2", "Fondo general de la aplicación"),
    ("Superficie · Blanco", "#FFFFFF", "Tarjetas, modales, tablas"),
    ("Borde · Arena", "#E4E2DA", "Bordes de tarjetas, divisores, inputs"),
    ("Texto principal", "#1C1B29", "Títulos y cuerpo"),
    ("Texto secundario", "#5E5C6E", "Etiquetas, ayudas, metadatos"),
    ("Índigo suave", "#ECEBFA", "Fondos de chips, ítem activo del menú, hover"),
]
TIPOGRAFIA = [
    ("Títulos", "Plus Jakarta Sans, Bold 700", "H1 32px · H2 24px · H3 18px"),
    ("Cuerpo e interfaz", "Inter, Regular 400 / Medium 500", "Cuerpo 15px · etiquetas 13px · botones 14px Semibold"),
    ("Cifras y KPIs", "Inter con números tabulares, Semibold 600", "KPI 28–36px"),
]
ESPACIADO = "Rejilla base de 8 px (4, 8, 16, 24, 32, 48, 64). Rejilla de 12 columnas, márgenes laterales de 32 px, gutter de 24 px."
FORMA = "Radio 12 px en tarjetas y modales, 8 px en inputs y botones, 999 px en chips. Sombra única suave: 0 2px 8px rgba(28,27,41,0.06)."
ICONOS = "Íconos de línea estilo Lucide, trazo 1.5 px, esquinas redondeadas, 20 px en menú y 16 px en línea con texto. Sin íconos rellenos ni 3D."
ILUSTRACION = ("Ilustraciones planas con formas geométricas simples en la paleta de la marca (índigo, terracota, menta, crema). "
               "Fotografía solo de producto: postres artesanales con luz natural cálida y fondo neutro. Sin fotos de personas reales.")
DENSIDAD = "Densidad media: aire generoso entre bloques (24–32 px), máximo 3 niveles de jerarquía por tarjeta, sin texto de relleno largo."
DISPOSITIVO = "Aplicación web de escritorio, ventana de navegador sin barra del sistema, 1920x1080, relación de aspecto 16:9."

SIDEBAR = ("Barra lateral izquierda fija de 248 px en Índigo #2D2A6E con el logotipo \"Rumbo\" (ícono de brújula en terracota + palabra en blanco) arriba; "
           "menú vertical con íconos de línea blancos y estos ítems: \"Inicio\", \"Radar\", \"Posicionamiento\", \"Análisis 4P\", "
           "\"Plan estratégico\", \"Inversión\", \"Promociones\", \"Aliados\", \"Métricas\"; abajo \"Configuración\" y el avatar circular con \"Dulce Mía\".")
TOPBAR = ("Barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, "
          "campana de notificaciones y el chip \"Plan Básico\".")

# ---------------------------------------------------------------------------
# PANTALLAS (mapa secuencial). Cada sección: (zona, descripción, [copys exactos])
# layout: "publico" | "emprendedor" | "aliado" | "admin" | "modal"
# ---------------------------------------------------------------------------
P = []

def pantalla(num, slug, titulo, rol, layout, objetivo, secciones, nota=""):
    P.append(dict(num=num, slug=f"{num:02d}_{slug}", titulo=titulo, rol=rol, layout=layout,
                  objetivo=objetivo, secciones=secciones, nota=nota))

pantalla(1, "landing", "Landing pública", "Visitante", "publico",
    "Presentar la propuesta de valor: un plan estratégico de marketing automatizado para microemprendedores, empezando por repostería.",
    [("Barra de navegación", "barra blanca con logotipo a la izquierda, enlaces al centro y dos botones a la derecha", ["Cómo funciona", "Precios", "Aliados", "Iniciar sesión", "Crear cuenta gratis"]),
     ("Hero", "dos columnas: a la izquierda título grande, subtítulo y botón terracota; a la derecha una ilustración plana de una laptop mostrando un gráfico de posicionamiento con un pastel y una brújula", [TAGLINE, "Analizamos a tu competencia cercana y te decimos qué precio, producto y promoción te conviene.", "Generar mi plan gratis"]),
     ("Cómo funciona", "tres tarjetas en fila con número grande, ícono de línea y texto corto", ["1. Cuéntanos de tu negocio", "2. Escaneamos tu zona", "3. Recibe tu plan y cuánto invertir"]),
     ("Prueba social", "franja crema con tres cifras grandes y su etiqueta (cifras ilustrativas)", ["+120 negocios piloto", "5 min para tu primer plan", "4P analizadas"]),
     ("Pie de página", "fondo índigo con enlaces en blanco", ["Términos", "Privacidad", "Contacto"])],
    nota="Las cifras de prueba social son de maqueta; se validan con el Product Owner.")

pantalla(2, "registro", "Registro con rol", "Visitante", "publico",
    "Crear cuenta eligiendo el tipo de usuario: emprendedor o aliado (proveedor de servicios).",
    [("Panel izquierdo", "40% del ancho, fondo índigo con ilustración plana de un local de postres y una frase", ["Empieza con el pie derecho"]),
     ("Formulario", "60% del ancho, fondo blanco, título, selector de rol en dos tarjetas seleccionables (la de emprendedor activa con borde terracota), campos apilados y botón ancho", ["Crea tu cuenta", "Soy emprendedor", "Soy aliado", "Nombre completo", "Correo", "Contraseña", "Acepto los términos y la política de privacidad", "Crear cuenta"]),
     ("Pie del formulario", "texto pequeño centrado con enlace", ["¿Ya tienes cuenta? Inicia sesión"])])

pantalla(3, "login", "Inicio de sesión", "Emprendedor · Aliado · Admin", "publico",
    "Autenticarse con correo y contraseña, con error de credenciales visible.",
    [("Fondo", "fondo crema con ilustración geométrica muy sutil en las esquinas", []),
     ("Tarjeta central", "tarjeta blanca de 440 px centrada con logotipo arriba, título, dos campos, enlace de recuperación y botón índigo ancho", ["Bienvenido de vuelta", "Correo", "Contraseña", "¿Olvidaste tu contraseña?", "Ingresar"]),
     ("Mensaje de error", "debajo del campo contraseña, línea roja con ícono de alerta", ["Correo o contraseña incorrectos"]),
     ("Pie", "texto pequeño centrado", ["¿Nuevo en Rumbo? Crea tu cuenta"])])

pantalla(4, "onboarding_perfil_negocio", "Onboarding 1/4 · Perfil del negocio", "Emprendedor", "publico",
    "Capturar datos base del negocio con el mínimo esfuerzo (pedido explícito del profesor: que no sea tedioso).",
    [("Encabezado", "logotipo a la izquierda y barra de progreso de 4 pasos con el paso 1 activo en terracota", ["Paso 1 de 4 · Tu negocio"]),
     ("Formulario", "columna central de 640 px en tarjeta blanca: título, ayuda breve, selector de rubro con chips (Repostería activo), campos en dos columnas", ["¿Cómo se llama tu negocio?", "Dulce Mía Repostería", "Rubro", "Repostería", "Distrito", "Los Olivos", "¿Desde cuándo vendes?", "Menos de 1 año", "¿Dónde vendes hoy?", "Instagram", "WhatsApp", "Ferias"]),
     ("Acciones", "botón secundario a la izquierda y botón terracota a la derecha", ["Atrás", "Continuar"])])

pantalla(5, "onboarding_catalogo", "Onboarding 2/4 · Catálogo y precios", "Emprendedor", "publico",
    "Registrar productos con costo y precio para analizar Producto y Precio.",
    [("Encabezado", "barra de progreso con paso 2 activo", ["Paso 2 de 4 · Tus productos"]),
     ("Tabla editable", "tarjeta blanca con tabla de 4 filas: miniatura de foto del postre, nombre, costo, precio, margen calculado en verde", ["Producto", "Costo", "Precio", "Margen", "Torta de chocolate", "S/ 38", "S/ 65", "42%", "Cheesecake de maracuyá", "S/ 30", "S/ 55", "45%", "Alfajores x12", "S/ 9", "S/ 18", "50%"]),
     ("Agregar", "botón de texto con ícono más y zona punteada para subir fotos", ["+ Agregar producto", "Arrastra fotos de tus productos"]),
     ("Acciones", "botones al pie", ["Atrás", "Continuar"])])

pantalla(6, "onboarding_capital_metas", "Onboarding 3/4 · Capital y metas", "Emprendedor", "publico",
    "Capturar capital disponible, presupuesto de marketing y meta de ventas: base de las recomendaciones de inversión.",
    [("Encabezado", "barra de progreso con paso 3 activo", ["Paso 3 de 4 · Tu capital y tu meta"]),
     ("Campos", "tarjeta blanca con slider de presupuesto mensual, campo numérico de capital y selector de objetivo en tres tarjetas", ["Capital disponible para invertir", "S/ 1,500", "Presupuesto mensual para marketing", "S/ 300", "¿Qué quieres lograr primero?", "Mis primeras ventas", "Más clientes frecuentes", "Subir mi precio"]),
     ("Ayuda", "caja índigo suave con ícono de información", ["Usamos estos datos solo para calcular cuánto te conviene invertir."]),
     ("Acciones", "botones al pie", ["Atrás", "Continuar"])])

pantalla(7, "onboarding_competencia_zona", "Onboarding 4/4 · Zona de competencia", "Emprendedor", "publico",
    "Definir el radio de escaneo de competencia cercana sobre un mapa.",
    [("Encabezado", "barra de progreso con paso 4 activo", ["Paso 4 de 4 · Tu zona"]),
     ("Mapa", "mapa urbano estilizado en tonos crema y gris claro, con un pin terracota central y un círculo índigo translúcido de radio", ["Radio de búsqueda", "2 km"]),
     ("Panel lateral", "tarjeta derecha con slider de radio y casillas de fuentes a escanear", ["¿Qué analizamos?", "Negocios en mapas", "Reseñas públicas", "Precios publicados"]),
     ("Acción final", "botón terracota grande", ["Generar mi plan"])])

pantalla(8, "analisis_en_progreso", "Análisis en progreso", "Emprendedor", "publico",
    "Mostrar el avance del escaneo y del análisis con IA (el proceso tarda; se comunica por etapas).",
    [("Centro", "ilustración plana de una brújula girando sobre un mapa, título y barra de progreso al 65%", ["Estamos armando tu plan", "65%"]),
     ("Checklist de etapas", "lista vertical: dos etapas con check verde, una con spinner índigo y una en gris", ["Competencia encontrada: 14 negocios", "Reseñas analizadas", "Calculando tu posicionamiento…", "Redactando tu plan estratégico"]),
     ("Nota", "texto pequeño gris", ["Puede tardar hasta 1 minuto. Puedes cerrar esta pestaña, te avisaremos."])])

pantalla(9, "dashboard_emprendedor", "Dashboard del emprendedor", "Emprendedor", "emprendedor",
    "Resumen de un vistazo: posicionamiento, estado del plan, próximas acciones y presupuesto.",
    [("Saludo", "título y subtítulo arriba del contenido", ["Hola, Dulce Mía", "Tu plan de diciembre está listo"]),
     ("KPIs", "fila de 4 tarjetas KPI con cifra grande y variación", ["Posición en tu zona", "Gama media", "Competidores cercanos", "14", "Acciones del plan", "3 de 8", "Presupuesto sugerido", "S/ 280/mes"]),
     ("Bloque central", "a la izquierda mini mapa de posicionamiento (precio vs calidad percibida) con un punto terracota; a la derecha lista de próximas acciones con casillas", ["Tu posicionamiento", "Próximas acciones", "Lanzar combo navideño", "Publicar 3 fotos de producto", "Ajustar precio de alfajores"]),
     ("Aliado sugerido", "tarjeta horizontal con etiqueta Patrocinado en gris", ["Patrocinado", "Foto de producto profesional · Estudio Lumen", "Ver aliado"])])

pantalla(10, "radar_competencia", "Radar de competencia", "Emprendedor", "emprendedor",
    "Ver competidores cercanos clasificados por nivel de amenaza (rojo, ámbar, verde).",
    [("Filtros", "fila de chips y selector", ["Todos", "Amenaza alta", "Media", "Baja", "Radio: 2 km"]),
     ("Mapa", "60% izquierdo: mapa estilizado con pins de colores rojo, ámbar y verde y el pin propio en terracota", []),
     ("Lista", "40% derecho: tarjetas de competidores con nombre, distancia, precio promedio, calificación y chip de amenaza", ["Pastelería La Abuela", "0.8 km", "S/ 70 prom.", "4.6 ★", "Amenaza alta", "Sweet Corner", "1.4 km", "S/ 48 prom.", "Media"]),
     ("Leyenda", "pie con leyenda de colores", ["Rojo: compite directo en precio y producto"])])

pantalla(11, "mapa_posicionamiento", "Mapa de posicionamiento", "Emprendedor", "emprendedor",
    "Ubicar al negocio frente a la competencia en una matriz precio vs calidad percibida, como pidió el profesor.",
    [("Gráfico principal", "matriz de dispersión grande con eje X Precio y eje Y Calidad percibida, cuatro cuadrantes rotulados, puntos grises para competidores y punto terracota grande para el negocio", ["Precio", "Calidad percibida", "Premium", "Valor", "Económico", "Riesgo", "Tú"]),
     ("Lectura de la IA", "tarjeta derecha índigo suave con ícono de chispa", ["Lectura de tu posición", "Estás en gama media con buena calidad percibida. Hay espacio para subir 8–12% el precio de tortas."]),
     ("Acción", "botón secundario", ["Ver cómo llegar a Premium"])])

pantalla(12, "analisis_4p", "Análisis 4P", "Emprendedor", "emprendedor",
    "Diagnóstico por Producto, Precio, Plaza y Promoción con hallazgos y una puntuación por P.",
    [("Encabezado", "título y subtítulo", ["Análisis 4P", "Basado en 14 competidores y tu catálogo"]),
     ("Rejilla 2x2", "cuatro tarjetas iguales, cada una con ícono, nombre de la P, puntuación sobre 10 en una barra horizontal y dos hallazgos en viñetas", ["Producto", "7/10", "Tu cheesecake de maracuyá es único en tu zona", "Precio", "6/10", "Alfajores 20% por debajo del promedio", "Plaza", "5/10", "Solo vendes por WhatsApp; 9 de 14 competidores usan delivery", "Promoción", "4/10", "Publicas 1 vez por semana; el promedio es 4"]),
     ("Acción", "botón terracota alineado a la derecha", ["Ver mi plan estratégico"])])

pantalla(13, "plan_estrategico", "Plan estratégico generado", "Emprendedor", "emprendedor",
    "Mostrar el plan automatizado: objetivo, estrategias por P, acciones con cronograma y responsable.",
    [("Cabecera del plan", "tarjeta ancha con título, chip de estado y fecha", ["Plan estratégico · Diciembre", "Borrador", "Generado hoy"]),
     ("Objetivo", "bloque destacado con borde izquierdo terracota", ["Objetivo: conseguir 40 pedidos en 30 días"]),
     ("Estrategias", "tres tarjetas en fila con etiqueta de P", ["Producto: destacar el cheesecake de maracuyá", "Precio: combo navideño S/ 85", "Plaza: activar delivery en 3 km"]),
     ("Cronograma", "línea de tiempo horizontal de 4 semanas con acciones como barras de color", ["Semana 1", "Semana 2", "Semana 3", "Semana 4"]),
     ("Barra de validación", "franja fija inferior blanca con pregunta y tres botones", ["¿Te parece este plan?", "Ajustar", "Regenerar", "Sí, aprobar plan"])])

pantalla(14, "ajuste_plan", "Ajuste del plan (ciclo de validación)", "Emprendedor", "modal",
    "Panel lateral para pedir cambios al plan en lenguaje simple: implementa el ciclo «¿te parece? sí/no» del profesor.",
    [("Fondo", "la pantalla del plan estratégico atenuada con capa oscura al 40%", []),
     ("Panel lateral derecho", "panel blanco de 480 px con título, chips de ajustes rápidos y un área de texto", ["Ajustar mi plan", "Menos presupuesto", "Más rápido", "Sin delivery", "Otro objetivo", "Cuéntanos qué cambiarías", "Prefiero enfocarme en ferias, no en delivery"]),
     ("Acciones", "botones al pie del panel", ["Cancelar", "Aplicar cambios"])])

pantalla(15, "recomendacion_inversion", "Recomendación de inversión", "Emprendedor", "emprendedor",
    "Decir cuánto invertir y en qué, según el capital declarado, con retorno estimado.",
    [("Resumen", "tarjeta ancha con cifra grande y comparación con el capital", ["Invierte S/ 280 este mes", "19% de tu capital disponible"]),
     ("Distribución", "gráfico de dona a la izquierda con 4 segmentos y leyenda a la derecha", ["Anuncios en Instagram · S/ 120", "Fotos de producto · S/ 80", "Muestras gratis · S/ 50", "Delivery · S/ 30"]),
     ("Proyección", "tarjeta con gráfico de barras pequeño de 4 semanas y texto de retorno", ["Retorno estimado", "S/ 650 – S/ 900 en ventas adicionales"]),
     ("Advertencia", "caja ámbar con ícono", ["Estimación referencial. Ajusta según tus resultados reales."])])

pantalla(16, "promociones_sugeridas", "Promociones sugeridas", "Emprendedor", "emprendedor",
    "Listar promociones concretas derivadas del análisis de competencia y reseñas.",
    [("Filtros", "pestañas", ["Todas", "Por precio", "Por temporada", "Para clientes nuevos"]),
     ("Tarjetas", "rejilla de 3 tarjetas con foto de producto arriba, título, porqué, costo estimado y botón", ["Combo navideño", "3 competidores no tienen combo", "Costo: S/ 40", "Agregar al plan", "2x1 en alfajores los martes", "Día con menos pedidos en tu zona", "Muestra gratis en feria", "Clientes de La Abuela se quejan de demora"]),
     ("Pie", "texto pequeño", ["Sugerencias generadas con IA a partir de reseñas públicas."])])

pantalla(17, "marketplace_aliados", "Marketplace de aliados", "Emprendedor", "emprendedor",
    "Conectar al emprendedor con proveedores de servicios (modelo de comisión) y mostrar anuncios patrocinados.",
    [("Buscador", "barra de búsqueda y chips de categorías", ["Busca un servicio", "Fotografía", "Diseño", "Delivery", "Empaques", "Imprenta"]),
     ("Destacado", "tarjeta ancha con borde terracota y etiqueta", ["Patrocinado", "Empaques Kraft Lima", "10% de descuento para usuarios Rumbo"]),
     ("Rejilla", "6 tarjetas de aliados con logo circular, nombre, categoría, calificación, precio desde y botón", ["Estudio Lumen", "Fotografía", "4.8 ★", "Desde S/ 80", "Solicitar cotización", "Moto Express", "Delivery", "Desde S/ 6"])])

pantalla(18, "solicitud_cotizacion", "Solicitud de cotización", "Emprendedor", "modal",
    "Modal para pedir cotización a un aliado; la contratación genera comisión para la plataforma.",
    [("Fondo", "marketplace atenuado", []),
     ("Modal", "modal blanco centrado de 560 px con encabezado del aliado, campos y resumen", ["Solicitar cotización a Estudio Lumen", "¿Qué necesitas?", "Sesión de fotos para 8 productos", "Fecha deseada", "15/12/2026", "Presupuesto aproximado", "S/ 150"]),
     ("Acciones", "botones al pie", ["Cancelar", "Enviar solicitud"])])

pantalla(19, "seguimiento_metricas", "Seguimiento de resultados", "Emprendedor", "emprendedor",
    "Registrar ventas y comparar contra la meta del plan para cerrar el ciclo y reajustar.",
    [("KPIs", "fila de 3 tarjetas", ["Pedidos", "26 / 40", "Ventas", "S/ 1,640", "Inversión usada", "S/ 190 / 280"]),
     ("Gráfico", "gráfico de líneas grande: línea índigo real vs línea punteada gris de meta, 4 semanas", ["Real", "Meta"]),
     ("Registro rápido", "tarjeta lateral con campos y botón", ["Registrar venta", "Producto", "Monto", "Guardar"]),
     ("Sugerencia", "caja menta con ícono", ["Vas al 65% de tu meta. Refuerza el combo navideño esta semana."])])

pantalla(20, "panel_aliado", "Panel del aliado", "Aliado", "aliado",
    "Que el proveedor vea solicitudes recibidas, ingresos y estado de sus anuncios.",
    [("KPIs", "fila de 4 tarjetas", ["Solicitudes nuevas", "5", "Trabajos cerrados", "12", "Ingresos del mes", "S/ 2,340", "Comisión Rumbo", "S/ 234"]),
     ("Tabla", "tabla de solicitudes con estado en chips de color", ["Cliente", "Servicio", "Fecha", "Estado", "Dulce Mía Repostería", "Sesión de fotos", "15/12", "Pendiente", "Responder"]),
     ("Anuncio activo", "tarjeta lateral con métricas", ["Tu anuncio", "1,204 impresiones", "38 clics", "Crear anuncio"])],
    nota="Monto de comisión de ejemplo; el % se valida en la Iteración 1A.")

pantalla(21, "crear_anuncio", "Crear anuncio patrocinado", "Aliado", "aliado",
    "Formulario para que el aliado compre visibilidad dentro de la app (modelo de anuncios).",
    [("Formulario", "columna izquierda con campos", ["Crear anuncio", "Título del anuncio", "Fotos de producto profesionales", "Público", "Repostería · Lima Norte", "Duración", "7 días", "Presupuesto", "S/ 50"]),
     ("Vista previa", "columna derecha mostrando cómo se verá la tarjeta Patrocinado dentro del dashboard del emprendedor", ["Vista previa", "Patrocinado"]),
     ("Acciones", "botones al pie", ["Guardar borrador", "Pagar y publicar"])])

pantalla(22, "panel_admin", "Panel de administración", "Administrador", "admin",
    "Supervisar usuarios, comisiones, anuncios y telemetría técnica (base de la Matriz de Métricas, Bloque A).",
    [("KPIs", "fila de 4 tarjetas", ["Emprendedores activos", "128", "Planes generados", "214", "Comisiones del mes", "S/ 1,870", "Latencia p95", "820 ms"]),
     ("Embudo", "gráfico de embudo horizontal", ["Registro", "Onboarding completo", "Plan generado", "Plan aprobado", "Aliado contratado"]),
     ("Tablas", "dos tablas lado a lado", ["Últimos usuarios", "Anuncios por aprobar", "Aprobar", "Rechazar"]),
     ("Salud técnica", "tarjeta pequeña con chips", ["Errores 5xx: 0.4%", "API IA: operativa"])])

pantalla(23, "configuracion_cuenta", "Configuración de cuenta", "Emprendedor · Aliado", "emprendedor",
    "Editar perfil, negocio, plan de suscripción, notificaciones y privacidad.",
    [("Pestañas", "pestañas horizontales", ["Perfil", "Mi negocio", "Suscripción", "Notificaciones", "Privacidad"]),
     ("Formulario", "pestaña Mi negocio activa con campos en dos columnas", ["Nombre del negocio", "Dulce Mía Repostería", "Distrito", "Los Olivos", "Capital disponible", "S/ 1,500"]),
     ("Zona de riesgo", "tarjeta con borde rojo al final", ["Eliminar cuenta", "Esta acción no se puede deshacer."]),
     ("Acción", "botón índigo", ["Guardar cambios"])])

pantalla(24, "estado_vacio_sin_plan", "Estado vacío · Sin plan", "Emprendedor", "emprendedor",
    "Guiar al usuario que aún no completó el onboarding.",
    [("Centro", "ilustración plana de una brújula sobre un mapa en blanco, título, texto y botón", ["Aún no tienes un plan", "Completa 4 pasos y en minutos tendrás tu plan estratégico.", "Empezar ahora"]),
     ("Progreso", "indicador pequeño debajo", ["Llevas 1 de 4 pasos"])])

pantalla(25, "estado_error", "Estado de error", "Todos", "emprendedor",
    "Comunicar un fallo del análisis o de conexión con salida clara.",
    [("Centro", "ilustración plana de una brújula con la aguja rota, título, explicación y dos botones", ["No pudimos terminar tu análisis", "El servicio de búsqueda no respondió. Tus datos están guardados.", "Reintentar", "Volver al inicio"]),
     ("Detalle", "texto pequeño gris", ["Código de error: ANL-504"])])

# ---------------------------------------------------------------------------
# Utilidades de texto
# ---------------------------------------------------------------------------
def quote_list(items):
    return ", ".join(f"\"{c}\"" for c in items)

def paleta_md():
    return "\n".join(f"| {n} | `{h}` | {u} |" for n, h, u in PALETA)

def guia_estilo_md():
    tip = "\n".join(f"| {a} | {b} | {c} |" for a, b, c in TIPOGRAFIA)
    return f"""## Guía de Estilo Maestra (Design System base v1)

**Marca:** {APP} — "{TAGLINE}". Tono: cercano, claro y práctico. Habla de tú. Frases cortas.

### Paleta
| Rol | HEX | Uso |
|---|---|---|
{paleta_md()}

### Tipografía
| Uso | Fuente | Tamaños |
|---|---|---|
{tip}

### Espaciado y rejilla
{ESPACIADO}

### Forma y elevación
{FORMA}

### Iconografía
{ICONOS}

### Ilustración y fotografía
{ILUSTRACION}

### Densidad visual
{DENSIDAD}

### Dispositivo
{DISPOSITIVO}

### Componentes compartidos
- **Sidebar (vistas de emprendedor):** {SIDEBAR}
- **Topbar:** {TOPBAR}
- **Chip "Patrocinado":** fondo `#ECEBFA`, texto `#5E5C6E`, 12px, siempre visible en anuncios.
"""

def mapa_tabla():
    filas = "\n".join(f"| `{p['slug']}` | {p['titulo']} | {p['rol']} |" for p in P)
    return f"| Archivo / imagen | Pantalla | Rol |\n|---|---|---|\n{filas}"

def layout_desc_gemini(p):
    l = p["layout"]
    if l == "emprendedor":
        return f"A la izquierda, {SIDEBAR.replace('Barra lateral izquierda fija', 'una barra lateral fija')} El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, {TOPBAR[0].lower() + TOPBAR[1:]} El área de contenido tiene fondo crema #F7F6F2."
    if l == "aliado":
        return ("A la izquierda, barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo \"Rumbo\" y el chip \"Aliado\", y el menú: "
                "\"Inicio\", \"Solicitudes\", \"Mis servicios\", \"Anuncios\", \"Pagos\", \"Configuración\". Arriba, barra blanca de 64 px con el título de la sección. Contenido sobre fondo crema #F7F6F2.")
    if l == "admin":
        return ("A la izquierda, barra lateral fija de 248 px en #1C1B29 (casi negro) con el logotipo \"Rumbo Admin\" y el menú: "
                "\"Resumen\", \"Usuarios\", \"Aliados\", \"Anuncios\", \"Comisiones\", \"Telemetría\". Arriba, barra blanca de 64 px. Contenido sobre fondo crema #F7F6F2.")
    if l == "modal":
        return "Es una superposición: la pantalla de fondo se ve atenuada y desenfocada levemente, y el elemento principal flota encima con sombra suave."
    return "Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2."

def layout_bloque_chatgpt(p):
    l = p["layout"]
    if l == "emprendedor":
        return f"- Sidebar emprendedor (248 px, #2D2A6E): logo \"Rumbo\"; ítems \"Inicio\", \"Radar\", \"Posicionamiento\", \"Análisis 4P\", \"Plan estratégico\", \"Inversión\", \"Promociones\", \"Aliados\", \"Métricas\"; abajo \"Configuración\" + avatar \"Dulce Mía\". Ítem activo: fondo #ECEBFA.\n- Topbar 64 px blanca: título de sección, buscador, campana, chip \"Plan Básico\"."
    if l == "aliado":
        return "- Sidebar aliado (248 px, #2D2A6E): logo \"Rumbo\" + chip \"Aliado\"; ítems \"Inicio\", \"Solicitudes\", \"Mis servicios\", \"Anuncios\", \"Pagos\", \"Configuración\".\n- Topbar 64 px blanca con título de sección."
    if l == "admin":
        return "- Sidebar admin (248 px, #1C1B29): logo \"Rumbo Admin\"; ítems \"Resumen\", \"Usuarios\", \"Aliados\", \"Anuncios\", \"Comisiones\", \"Telemetría\".\n- Topbar 64 px blanca."
    if l == "modal":
        return "- Capa base: pantalla de origen atenuada (overlay #1C1B29 al 40%).\n- Capa superior: componente flotante con sombra 0 8px 24px rgba(28,27,41,0.12)."
    return "- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px."

# ---------------------------------------------------------------------------
# Plantilla GEMINI: narrativa espacial, iluminación, texto corto entre comillas, AR al final
# ---------------------------------------------------------------------------
def prompt_gemini(p):
    zonas = []
    conectores = ["En la parte superior", "Debajo", "Luego", "Más abajo", "Al final"]
    for i, (zona, desc, copys) in enumerate(p["secciones"]):
        con = conectores[min(i, len(conectores) - 1)]
        txt = f"{con}, la zona «{zona}»: {desc}."
        if copys:
            txt += f" Textos visibles: {quote_list(copys)}."
        zonas.append(txt)
    ref = ("Esta es la primera pantalla: define el estilo de todo el sistema."
           if p["num"] == 1 else
           "Antes de enviar este prompt, adjunta como imagen de referencia `01_landing.png` (y `09_dashboard_emprendedor.png` si ya existe) "
           "y escribe primero: «Usa la imagen adjunta como referencia exacta de paleta, tipografía, íconos y estilo de tarjetas».")
    return f"""# {p['slug']}

GUARDAR IMAGEN GENERADA COMO: {p['slug']}.png

- **Pantalla:** {p['titulo']}
- **Rol:** {p['rol']}
- **Objetivo UX:** {p['objetivo']}
- **Herramienta:** Gemini (generación de imagen) · Iteración 0 · UX/UI v1

## Referencia visual
{ref}

## Prompt (copiar desde aquí)

Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "{APP}", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «{p['titulo']}». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: {layout_desc_gemini(p)}
{chr(10).join(zonas)}

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.

## Notas
{p['nota'] or 'Sin notas adicionales.'}
"""

# ---------------------------------------------------------------------------
# Plantilla CHATGPT: bloques etiquetados, grid, render de texto, negativos
# ---------------------------------------------------------------------------
def prompt_chatgpt(p):
    layout = []
    comp = []
    for i, (zona, desc, copys) in enumerate(p["secciones"], start=1):
        layout.append(f"{i}. **{zona}** — {desc}.")
        if copys:
            comp.append(f"- {zona}: " + " · ".join(f"«{c}»" for c in copys))
    cont = ("Es la pantalla ancla del sistema. Si generas otras pantallas en este mismo chat, mantén idéntico el estilo de esta."
            if p["num"] == 1 else
            "Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. "
            "Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».")
    return f"""# {p['slug']}

GUARDAR IMAGEN GENERADA COMO: {p['slug']}.png

| Campo | Valor |
|---|---|
| Pantalla | {p['titulo']} |
| Rol | {p['rol']} |
| Objetivo UX | {p['objetivo']} |
| Herramienta | ChatGPT (generación de imagen) · Iteración 0 · UX/UI v1 |

## Prompt (copiar desde aquí)

[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «{p['titulo']}» de la web app "{APP}" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

[DISPOSITIVO Y ASPECT RATIO]
- Web de escritorio, 1920x1080 px, 16:9, horizontal.
- Sin marco de navegador, sin laptop, sin manos, sin fondo exterior.

[PALETA Y TIPOGRAFÍA]
- Primario #2D2A6E · CTA #C2410C (texto blanco) · Éxito #1F8A70 · Alerta #F5A524 · Error #D93A3F
- Fondo #F7F6F2 · Tarjetas #FFFFFF con borde 1px #E4E2DA · Texto #1C1B29 / secundario #5E5C6E · Activo #ECEBFA
- Títulos: Plus Jakarta Sans Bold (H1 32px, H2 24px). Cuerpo: Inter 15px. KPIs: Inter Semibold 28–36px, números tabulares.
- Radios: tarjetas 12px, botones e inputs 8px, chips totalmente redondeados.

[LAYOUT POR SECCIONES]
Rejilla de 12 columnas, gutter 24px, márgenes 32px, espaciado múltiplo de 8px.
{layout_bloque_chatgpt(p)}
{chr(10).join(layout)}

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
{chr(10).join(comp) if comp else '- (Sin textos adicionales)'}

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
{cont}

## Notas
{p['nota'] or 'Sin notas adicionales.'}
"""

# ---------------------------------------------------------------------------
# README por herramienta
# ---------------------------------------------------------------------------
def readme(herramienta):
    if herramienta == "Gemini":
        consejos = """1. Genera primero `01_landing` sola. Si el estilo no convence, regenera hasta aprobarlo: será la referencia.
2. En cada prompt siguiente, adjunta `01_landing.png` como imagen de referencia (botón de adjuntar en Gemini) y escribe antes del prompt: «Usa la imagen adjunta como referencia exacta de paleta, tipografía, íconos y estilo de tarjetas».
3. Desde la `09`, adjunta también `09_dashboard_emprendedor.png` para fijar la barra lateral.
4. Si un texto sale deformado, pide: «Corrige solo el texto "…", no cambies nada más».
5. Gemini responde mejor a descripciones espaciales (arriba/abajo, izquierda/derecha): no las acortes."""
    else:
        consejos = """1. Abre un chat nuevo solo para este proyecto y genera las pantallas en orden, en ese mismo chat (ChatGPT mantiene el contexto visual de la sesión).
2. Genera primero `01_landing`. Apruébala antes de seguir.
3. Si cambias de chat, adjunta `01_landing.png` y `09_dashboard_emprendedor.png` y pide «Mantén exactamente el mismo sistema visual».
4. Para corregir texto usa la edición por zona (seleccionar área) y pide solo el cambio puntual.
5. Respeta los bloques etiquetados; no mezcles el contenido entre bloques."""
    return f"""# 00_README_instrucciones · Prompts UX/UI v1 para {herramienta}

**Proyecto:** {APP} — plan estratégico de marketing automatizado para microemprendedores (MVP: repostería, Lima).
**Iteración:** 0 · UX/UI v1 conceptual.
**Curso:** Desarrollo Adaptativo e Integrado — UNI.

## Regla de guardado (obligatoria)
Cada archivo `##_nombre.md` produce UNA imagen. Guárdala con el nombre exacto que indica su encabezado:
`GUARDAR IMAGEN GENERADA COMO: ##_nombre_de_la_pantalla.png`
Ejemplo: `09_dashboard_emprendedor.md` → `09_dashboard_emprendedor.png`.
Guarda todas en una carpeta `pantallas_{herramienta.lower()}/`.

## Orden de generación
{mapa_tabla()}

## Consejos de consistencia para {herramienta}
{consejos}

{guia_estilo_md()}

## Datos ficticios usados en las pantallas
Negocio de ejemplo: "{NEGOCIO}" (Los Olivos, Lima). Competidores, aliados y cifras son de maqueta y no representan negocios reales.
"""

# ---------------------------------------------------------------------------
def construir(nombre_zip, herramienta, fn):
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta = os.path.join(base, nombre_zip)
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("00_README_instrucciones.md", readme(herramienta).encode("utf-8"))
        for p in P:
            z.writestr(f"{p['slug']}.md", fn(p).encode("utf-8"))
    return ruta

if __name__ == "__main__":
    a = construir("UX_UI_Prompts_Gemini.zip", "Gemini", prompt_gemini)
    b = construir("UX_UI_Prompts_ChatGPT.zip", "ChatGPT", prompt_chatgpt)
    print("Creado:", a)
    print("Creado:", b)
    print("Pantallas:", len(P))


# ---------------------------------------------------------------------------
# Markdown único con todos los prompts (Gemini + ChatGPT) por pantalla
# ---------------------------------------------------------------------------
def _solo_prompt(texto):
    """Extrae el bloque entre '## Prompt (copiar desde aquí)' y '## Notas'."""
    ini = texto.index("## Prompt (copiar desde aquí)") + len("## Prompt (copiar desde aquí)")
    fin = texto.index("## Notas")
    return texto[ini:fin].strip()

def markdown_unico():
    out = [f"# {APP} · Todos los prompts UX/UI v1 (Gemini + ChatGPT)\n",
           "Iteración 0 · Curso Desarrollo Adaptativo e Integrado (UNI).\n",
           "Cada pantalla trae dos prompts: uno para **Gemini** y otro para **ChatGPT**. "
           "Copia solo el contenido del bloque de código. Guarda cada imagen con el nombre indicado.\n",
           "## Índice\n"]
    out += [f"{p['num']}. [{p['slug']} · {p['titulo']}](#{p['slug']})" for p in P]
    out.append("\n## Cómo usar\n")
    out.append("- **Gemini:** genera `01_landing` primero. Desde la 02, adjunta `01_landing.png` (y desde la 09 también `09_dashboard_emprendedor.png`) como imagen de referencia y escribe antes del prompt: «Usa la imagen adjunta como referencia exacta de paleta, tipografía, íconos y estilo de tarjetas».")
    out.append("- **ChatGPT:** genera todas en el mismo chat y en orden. Si cambias de chat, adjunta `01_landing.png` y `09_dashboard_emprendedor.png`.\n")
    out.append(guia_estilo_md().replace("## Guía", "## Guía", 1))
    for p in P:
        out.append("\n---\n")
        out.append(f"<a id=\"{p['slug']}\"></a>\n## {p['slug']} · {p['titulo']}\n")
        out.append(f"**GUARDAR IMAGEN GENERADA COMO:** `{p['slug']}.png`  \n**Rol:** {p['rol']}  \n**Objetivo UX:** {p['objetivo']}\n")
        if p["nota"]:
            out.append(f"> Nota: {p['nota']}\n")
        out.append("### Prompt para Gemini\n")
        out.append("```text\n" + _solo_prompt(prompt_gemini(p)) + "\n```\n")
        out.append("### Prompt para ChatGPT\n")
        out.append("```text\n" + _solo_prompt(prompt_chatgpt(p)) + "\n```\n")
    return "\n".join(out)

if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta = os.path.join(base, "UX_UI_Todos_los_Prompts.md")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(markdown_unico())
    print("Creado:", ruta)
