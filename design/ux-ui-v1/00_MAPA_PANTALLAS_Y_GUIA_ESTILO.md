# Iteración 0 · Mapa de pantallas y Guía de Estilo Maestra (UX/UI v1)

Proyecto **Rumbo** · Curso Desarrollo Adaptativo e Integrado (UNI) · Estado: **pendiente de VISTO BUENO**.

## Flujo secuencial

```
Visitante:   01 Landing → 02 Registro → 03 Login
Emprendedor: 04 Perfil → 05 Catálogo → 06 Capital y metas → 07 Zona → 08 Análisis en progreso
             → 09 Dashboard → 10 Radar → 11 Posicionamiento → 12 Análisis 4P
             → 13 Plan estratégico ⇄ 14 Ajuste del plan (ciclo «¿te parece?»)
             → 15 Inversión → 16 Promociones → 17 Aliados → 18 Cotización (comisión)
             → 19 Seguimiento → (reajuste del plan)
Aliado:      20 Panel aliado → 21 Crear anuncio (anuncios)
Admin:       22 Panel admin
Transversal: 23 Configuración · 24 Estado vacío · 25 Estado de error
```

## Mapa de pantallas
| Archivo / imagen | Pantalla | Rol |
|---|---|---|
| `01_landing` | Landing pública | Visitante |
| `02_registro` | Registro con rol | Visitante |
| `03_login` | Inicio de sesión | Emprendedor · Aliado · Admin |
| `04_onboarding_perfil_negocio` | Onboarding 1/4 · Perfil del negocio | Emprendedor |
| `05_onboarding_catalogo` | Onboarding 2/4 · Catálogo y precios | Emprendedor |
| `06_onboarding_capital_metas` | Onboarding 3/4 · Capital y metas | Emprendedor |
| `07_onboarding_competencia_zona` | Onboarding 4/4 · Zona de competencia | Emprendedor |
| `08_analisis_en_progreso` | Análisis en progreso | Emprendedor |
| `09_dashboard_emprendedor` | Dashboard del emprendedor | Emprendedor |
| `10_radar_competencia` | Radar de competencia | Emprendedor |
| `11_mapa_posicionamiento` | Mapa de posicionamiento | Emprendedor |
| `12_analisis_4p` | Análisis 4P | Emprendedor |
| `13_plan_estrategico` | Plan estratégico generado | Emprendedor |
| `14_ajuste_plan` | Ajuste del plan (ciclo de validación) | Emprendedor |
| `15_recomendacion_inversion` | Recomendación de inversión | Emprendedor |
| `16_promociones_sugeridas` | Promociones sugeridas | Emprendedor |
| `17_marketplace_aliados` | Marketplace de aliados | Emprendedor |
| `18_solicitud_cotizacion` | Solicitud de cotización | Emprendedor |
| `19_seguimiento_metricas` | Seguimiento de resultados | Emprendedor |
| `20_panel_aliado` | Panel del aliado | Aliado |
| `21_crear_anuncio` | Crear anuncio patrocinado | Aliado |
| `22_panel_admin` | Panel de administración | Administrador |
| `23_configuracion_cuenta` | Configuración de cuenta | Emprendedor · Aliado |
| `24_estado_vacio_sin_plan` | Estado vacío · Sin plan | Emprendedor |
| `25_estado_error` | Estado de error | Todos |

## Objetivo UX por pantalla
- **01_landing** — Presentar la propuesta de valor: un plan estratégico de marketing automatizado para microemprendedores, empezando por repostería.
- **02_registro** — Crear cuenta eligiendo el tipo de usuario: emprendedor o aliado (proveedor de servicios).
- **03_login** — Autenticarse con correo y contraseña, con error de credenciales visible.
- **04_onboarding_perfil_negocio** — Capturar datos base del negocio con el mínimo esfuerzo (pedido explícito del profesor: que no sea tedioso).
- **05_onboarding_catalogo** — Registrar productos con costo y precio para analizar Producto y Precio.
- **06_onboarding_capital_metas** — Capturar capital disponible, presupuesto de marketing y meta de ventas: base de las recomendaciones de inversión.
- **07_onboarding_competencia_zona** — Definir el radio de escaneo de competencia cercana sobre un mapa.
- **08_analisis_en_progreso** — Mostrar el avance del escaneo y del análisis con IA (el proceso tarda; se comunica por etapas).
- **09_dashboard_emprendedor** — Resumen de un vistazo: posicionamiento, estado del plan, próximas acciones y presupuesto.
- **10_radar_competencia** — Ver competidores cercanos clasificados por nivel de amenaza (rojo, ámbar, verde).
- **11_mapa_posicionamiento** — Ubicar al negocio frente a la competencia en una matriz precio vs calidad percibida, como pidió el profesor.
- **12_analisis_4p** — Diagnóstico por Producto, Precio, Plaza y Promoción con hallazgos y una puntuación por P.
- **13_plan_estrategico** — Mostrar el plan automatizado: objetivo, estrategias por P, acciones con cronograma y responsable.
- **14_ajuste_plan** — Panel lateral para pedir cambios al plan en lenguaje simple: implementa el ciclo «¿te parece? sí/no» del profesor.
- **15_recomendacion_inversion** — Decir cuánto invertir y en qué, según el capital declarado, con retorno estimado.
- **16_promociones_sugeridas** — Listar promociones concretas derivadas del análisis de competencia y reseñas.
- **17_marketplace_aliados** — Conectar al emprendedor con proveedores de servicios (modelo de comisión) y mostrar anuncios patrocinados.
- **18_solicitud_cotizacion** — Modal para pedir cotización a un aliado; la contratación genera comisión para la plataforma.
- **19_seguimiento_metricas** — Registrar ventas y comparar contra la meta del plan para cerrar el ciclo y reajustar.
- **20_panel_aliado** — Que el proveedor vea solicitudes recibidas, ingresos y estado de sus anuncios.
- **21_crear_anuncio** — Formulario para que el aliado compre visibilidad dentro de la app (modelo de anuncios).
- **22_panel_admin** — Supervisar usuarios, comisiones, anuncios y telemetría técnica (base de la Matriz de Métricas, Bloque A).
- **23_configuracion_cuenta** — Editar perfil, negocio, plan de suscripción, notificaciones y privacidad.
- **24_estado_vacio_sin_plan** — Guiar al usuario que aún no completó el onboarding.
- **25_estado_error** — Comunicar un fallo del análisis o de conexión con salida clara.

## Guía de Estilo Maestra (Design System base v1)

**Marca:** Rumbo — "Tu plan de marketing, listo en minutos". Tono: cercano, claro y práctico. Habla de tú. Frases cortas.

### Paleta
| Rol | HEX | Uso |
|---|---|---|
| Primario · Índigo Rumbo | `#2D2A6E` | Sidebar, encabezados, botones primarios (texto blanco, contraste 12.6:1) |
| Acento · Terracota | `#C2410C` | CTA principal y resaltados clave (texto blanco, contraste 5.2:1) |
| Éxito · Menta oscuro | `#1F8A70` | Indicadores positivos, oportunidades, metas cumplidas |
| Advertencia · Ámbar | `#F5A524` | Alertas medias, competencia moderada (texto oscuro encima) |
| Error · Rojo | `#D93A3F` | Errores, competencia fuerte en el radar |
| Fondo · Crema | `#F7F6F2` | Fondo general de la aplicación |
| Superficie · Blanco | `#FFFFFF` | Tarjetas, modales, tablas |
| Borde · Arena | `#E4E2DA` | Bordes de tarjetas, divisores, inputs |
| Texto principal | `#1C1B29` | Títulos y cuerpo |
| Texto secundario | `#5E5C6E` | Etiquetas, ayudas, metadatos |
| Índigo suave | `#ECEBFA` | Fondos de chips, ítem activo del menú, hover |

### Tipografía
| Uso | Fuente | Tamaños |
|---|---|---|
| Títulos | Plus Jakarta Sans, Bold 700 | H1 32px · H2 24px · H3 18px |
| Cuerpo e interfaz | Inter, Regular 400 / Medium 500 | Cuerpo 15px · etiquetas 13px · botones 14px Semibold |
| Cifras y KPIs | Inter con números tabulares, Semibold 600 | KPI 28–36px |

### Espaciado y rejilla
Rejilla base de 8 px (4, 8, 16, 24, 32, 48, 64). Rejilla de 12 columnas, márgenes laterales de 32 px, gutter de 24 px.

### Forma y elevación
Radio 12 px en tarjetas y modales, 8 px en inputs y botones, 999 px en chips. Sombra única suave: 0 2px 8px rgba(28,27,41,0.06).

### Iconografía
Íconos de línea estilo Lucide, trazo 1.5 px, esquinas redondeadas, 20 px en menú y 16 px en línea con texto. Sin íconos rellenos ni 3D.

### Ilustración y fotografía
Ilustraciones planas con formas geométricas simples en la paleta de la marca (índigo, terracota, menta, crema). Fotografía solo de producto: postres artesanales con luz natural cálida y fondo neutro. Sin fotos de personas reales.

### Densidad visual
Densidad media: aire generoso entre bloques (24–32 px), máximo 3 niveles de jerarquía por tarjeta, sin texto de relleno largo.

### Dispositivo
Aplicación web de escritorio, ventana de navegador sin barra del sistema, 1920x1080, relación de aspecto 16:9.

### Componentes compartidos
- **Sidebar (vistas de emprendedor):** Barra lateral izquierda fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía".
- **Topbar:** Barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico".
- **Chip "Patrocinado":** fondo `#ECEBFA`, texto `#5E5C6E`, 12px, siempre visible en anuncios.
