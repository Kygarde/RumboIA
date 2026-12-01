# Rumbo · Todos los prompts UX/UI v1 (Gemini + ChatGPT)

Iteración 0 · Curso Desarrollo Adaptativo e Integrado (UNI).

Cada pantalla trae dos prompts: uno para **Gemini** y otro para **ChatGPT**. Copia solo el contenido del bloque de código. Guarda cada imagen con el nombre indicado.

## Índice

1. [01_landing · Landing pública](#01_landing)
2. [02_registro · Registro con rol](#02_registro)
3. [03_login · Inicio de sesión](#03_login)
4. [04_onboarding_perfil_negocio · Onboarding 1/4 · Perfil del negocio](#04_onboarding_perfil_negocio)
5. [05_onboarding_catalogo · Onboarding 2/4 · Catálogo y precios](#05_onboarding_catalogo)
6. [06_onboarding_capital_metas · Onboarding 3/4 · Capital y metas](#06_onboarding_capital_metas)
7. [07_onboarding_competencia_zona · Onboarding 4/4 · Zona de competencia](#07_onboarding_competencia_zona)
8. [08_analisis_en_progreso · Análisis en progreso](#08_analisis_en_progreso)
9. [09_dashboard_emprendedor · Dashboard del emprendedor](#09_dashboard_emprendedor)
10. [10_radar_competencia · Radar de competencia](#10_radar_competencia)
11. [11_mapa_posicionamiento · Mapa de posicionamiento](#11_mapa_posicionamiento)
12. [12_analisis_4p · Análisis 4P](#12_analisis_4p)
13. [13_plan_estrategico · Plan estratégico generado](#13_plan_estrategico)
14. [14_ajuste_plan · Ajuste del plan (ciclo de validación)](#14_ajuste_plan)
15. [15_recomendacion_inversion · Recomendación de inversión](#15_recomendacion_inversion)
16. [16_promociones_sugeridas · Promociones sugeridas](#16_promociones_sugeridas)
17. [17_marketplace_aliados · Marketplace de aliados](#17_marketplace_aliados)
18. [18_solicitud_cotizacion · Solicitud de cotización](#18_solicitud_cotizacion)
19. [19_seguimiento_metricas · Seguimiento de resultados](#19_seguimiento_metricas)
20. [20_panel_aliado · Panel del aliado](#20_panel_aliado)
21. [21_crear_anuncio · Crear anuncio patrocinado](#21_crear_anuncio)
22. [22_panel_admin · Panel de administración](#22_panel_admin)
23. [23_configuracion_cuenta · Configuración de cuenta](#23_configuracion_cuenta)
24. [24_estado_vacio_sin_plan · Estado vacío · Sin plan](#24_estado_vacio_sin_plan)
25. [25_estado_error · Estado de error](#25_estado_error)

## Cómo usar

- **Gemini:** genera `01_landing` primero. Desde la 02, adjunta `01_landing.png` (y desde la 09 también `09_dashboard_emprendedor.png`) como imagen de referencia y escribe antes del prompt: «Usa la imagen adjunta como referencia exacta de paleta, tipografía, íconos y estilo de tarjetas».
- **ChatGPT:** genera todas en el mismo chat y en orden. Si cambias de chat, adjunta `01_landing.png` y `09_dashboard_emprendedor.png`.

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


---

<a id="01_landing"></a>
## 01_landing · Landing pública

**GUARDAR IMAGEN GENERADA COMO:** `01_landing.png`  
**Rol:** Visitante  
**Objetivo UX:** Presentar la propuesta de valor: un plan estratégico de marketing automatizado para microemprendedores, empezando por repostería.

> Nota: Las cifras de prueba social son de maqueta; se validan con el Product Owner.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Landing pública». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Barra de navegación»: barra blanca con logotipo a la izquierda, enlaces al centro y dos botones a la derecha. Textos visibles: "Cómo funciona", "Precios", "Aliados", "Iniciar sesión", "Crear cuenta gratis".
Debajo, la zona «Hero»: dos columnas: a la izquierda título grande, subtítulo y botón terracota; a la derecha una ilustración plana de una laptop mostrando un gráfico de posicionamiento con un pastel y una brújula. Textos visibles: "Tu plan de marketing, listo en minutos", "Analizamos a tu competencia cercana y te decimos qué precio, producto y promoción te conviene.", "Generar mi plan gratis".
Luego, la zona «Cómo funciona»: tres tarjetas en fila con número grande, ícono de línea y texto corto. Textos visibles: "1. Cuéntanos de tu negocio", "2. Escaneamos tu zona", "3. Recibe tu plan y cuánto invertir".
Más abajo, la zona «Prueba social»: franja crema con tres cifras grandes y su etiqueta (cifras ilustrativas). Textos visibles: "+120 negocios piloto", "5 min para tu primer plan", "4P analizadas".
Al final, la zona «Pie de página»: fondo índigo con enlaces en blanco. Textos visibles: "Términos", "Privacidad", "Contacto".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Landing pública» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Barra de navegación** — barra blanca con logotipo a la izquierda, enlaces al centro y dos botones a la derecha.
2. **Hero** — dos columnas: a la izquierda título grande, subtítulo y botón terracota; a la derecha una ilustración plana de una laptop mostrando un gráfico de posicionamiento con un pastel y una brújula.
3. **Cómo funciona** — tres tarjetas en fila con número grande, ícono de línea y texto corto.
4. **Prueba social** — franja crema con tres cifras grandes y su etiqueta (cifras ilustrativas).
5. **Pie de página** — fondo índigo con enlaces en blanco.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Barra de navegación: «Cómo funciona» · «Precios» · «Aliados» · «Iniciar sesión» · «Crear cuenta gratis»
- Hero: «Tu plan de marketing, listo en minutos» · «Analizamos a tu competencia cercana y te decimos qué precio, producto y promoción te conviene.» · «Generar mi plan gratis»
- Cómo funciona: «1. Cuéntanos de tu negocio» · «2. Escaneamos tu zona» · «3. Recibe tu plan y cuánto invertir»
- Prueba social: «+120 negocios piloto» · «5 min para tu primer plan» · «4P analizadas»
- Pie de página: «Términos» · «Privacidad» · «Contacto»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Es la pantalla ancla del sistema. Si generas otras pantallas en este mismo chat, mantén idéntico el estilo de esta.
```


---

<a id="02_registro"></a>
## 02_registro · Registro con rol

**GUARDAR IMAGEN GENERADA COMO:** `02_registro.png`  
**Rol:** Visitante  
**Objetivo UX:** Crear cuenta eligiendo el tipo de usuario: emprendedor o aliado (proveedor de servicios).

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Registro con rol». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Panel izquierdo»: 40% del ancho, fondo índigo con ilustración plana de un local de postres y una frase. Textos visibles: "Empieza con el pie derecho".
Debajo, la zona «Formulario»: 60% del ancho, fondo blanco, título, selector de rol en dos tarjetas seleccionables (la de emprendedor activa con borde terracota), campos apilados y botón ancho. Textos visibles: "Crea tu cuenta", "Soy emprendedor", "Soy aliado", "Nombre completo", "Correo", "Contraseña", "Acepto los términos y la política de privacidad", "Crear cuenta".
Luego, la zona «Pie del formulario»: texto pequeño centrado con enlace. Textos visibles: "¿Ya tienes cuenta? Inicia sesión".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Registro con rol» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Panel izquierdo** — 40% del ancho, fondo índigo con ilustración plana de un local de postres y una frase.
2. **Formulario** — 60% del ancho, fondo blanco, título, selector de rol en dos tarjetas seleccionables (la de emprendedor activa con borde terracota), campos apilados y botón ancho.
3. **Pie del formulario** — texto pequeño centrado con enlace.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Panel izquierdo: «Empieza con el pie derecho»
- Formulario: «Crea tu cuenta» · «Soy emprendedor» · «Soy aliado» · «Nombre completo» · «Correo» · «Contraseña» · «Acepto los términos y la política de privacidad» · «Crear cuenta»
- Pie del formulario: «¿Ya tienes cuenta? Inicia sesión»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="03_login"></a>
## 03_login · Inicio de sesión

**GUARDAR IMAGEN GENERADA COMO:** `03_login.png`  
**Rol:** Emprendedor · Aliado · Admin  
**Objetivo UX:** Autenticarse con correo y contraseña, con error de credenciales visible.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Inicio de sesión». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Fondo»: fondo crema con ilustración geométrica muy sutil en las esquinas.
Debajo, la zona «Tarjeta central»: tarjeta blanca de 440 px centrada con logotipo arriba, título, dos campos, enlace de recuperación y botón índigo ancho. Textos visibles: "Bienvenido de vuelta", "Correo", "Contraseña", "¿Olvidaste tu contraseña?", "Ingresar".
Luego, la zona «Mensaje de error»: debajo del campo contraseña, línea roja con ícono de alerta. Textos visibles: "Correo o contraseña incorrectos".
Más abajo, la zona «Pie»: texto pequeño centrado. Textos visibles: "¿Nuevo en Rumbo? Crea tu cuenta".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Inicio de sesión» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Fondo** — fondo crema con ilustración geométrica muy sutil en las esquinas.
2. **Tarjeta central** — tarjeta blanca de 440 px centrada con logotipo arriba, título, dos campos, enlace de recuperación y botón índigo ancho.
3. **Mensaje de error** — debajo del campo contraseña, línea roja con ícono de alerta.
4. **Pie** — texto pequeño centrado.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Tarjeta central: «Bienvenido de vuelta» · «Correo» · «Contraseña» · «¿Olvidaste tu contraseña?» · «Ingresar»
- Mensaje de error: «Correo o contraseña incorrectos»
- Pie: «¿Nuevo en Rumbo? Crea tu cuenta»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="04_onboarding_perfil_negocio"></a>
## 04_onboarding_perfil_negocio · Onboarding 1/4 · Perfil del negocio

**GUARDAR IMAGEN GENERADA COMO:** `04_onboarding_perfil_negocio.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Capturar datos base del negocio con el mínimo esfuerzo (pedido explícito del profesor: que no sea tedioso).

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Onboarding 1/4 · Perfil del negocio». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Encabezado»: logotipo a la izquierda y barra de progreso de 4 pasos con el paso 1 activo en terracota. Textos visibles: "Paso 1 de 4 · Tu negocio".
Debajo, la zona «Formulario»: columna central de 640 px en tarjeta blanca: título, ayuda breve, selector de rubro con chips (Repostería activo), campos en dos columnas. Textos visibles: "¿Cómo se llama tu negocio?", "Dulce Mía Repostería", "Rubro", "Repostería", "Distrito", "Los Olivos", "¿Desde cuándo vendes?", "Menos de 1 año", "¿Dónde vendes hoy?", "Instagram", "WhatsApp", "Ferias".
Luego, la zona «Acciones»: botón secundario a la izquierda y botón terracota a la derecha. Textos visibles: "Atrás", "Continuar".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Onboarding 1/4 · Perfil del negocio» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Encabezado** — logotipo a la izquierda y barra de progreso de 4 pasos con el paso 1 activo en terracota.
2. **Formulario** — columna central de 640 px en tarjeta blanca: título, ayuda breve, selector de rubro con chips (Repostería activo), campos en dos columnas.
3. **Acciones** — botón secundario a la izquierda y botón terracota a la derecha.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Encabezado: «Paso 1 de 4 · Tu negocio»
- Formulario: «¿Cómo se llama tu negocio?» · «Dulce Mía Repostería» · «Rubro» · «Repostería» · «Distrito» · «Los Olivos» · «¿Desde cuándo vendes?» · «Menos de 1 año» · «¿Dónde vendes hoy?» · «Instagram» · «WhatsApp» · «Ferias»
- Acciones: «Atrás» · «Continuar»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="05_onboarding_catalogo"></a>
## 05_onboarding_catalogo · Onboarding 2/4 · Catálogo y precios

**GUARDAR IMAGEN GENERADA COMO:** `05_onboarding_catalogo.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Registrar productos con costo y precio para analizar Producto y Precio.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Onboarding 2/4 · Catálogo y precios». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Encabezado»: barra de progreso con paso 2 activo. Textos visibles: "Paso 2 de 4 · Tus productos".
Debajo, la zona «Tabla editable»: tarjeta blanca con tabla de 4 filas: miniatura de foto del postre, nombre, costo, precio, margen calculado en verde. Textos visibles: "Producto", "Costo", "Precio", "Margen", "Torta de chocolate", "S/ 38", "S/ 65", "42%", "Cheesecake de maracuyá", "S/ 30", "S/ 55", "45%", "Alfajores x12", "S/ 9", "S/ 18", "50%".
Luego, la zona «Agregar»: botón de texto con ícono más y zona punteada para subir fotos. Textos visibles: "+ Agregar producto", "Arrastra fotos de tus productos".
Más abajo, la zona «Acciones»: botones al pie. Textos visibles: "Atrás", "Continuar".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Onboarding 2/4 · Catálogo y precios» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Encabezado** — barra de progreso con paso 2 activo.
2. **Tabla editable** — tarjeta blanca con tabla de 4 filas: miniatura de foto del postre, nombre, costo, precio, margen calculado en verde.
3. **Agregar** — botón de texto con ícono más y zona punteada para subir fotos.
4. **Acciones** — botones al pie.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Encabezado: «Paso 2 de 4 · Tus productos»
- Tabla editable: «Producto» · «Costo» · «Precio» · «Margen» · «Torta de chocolate» · «S/ 38» · «S/ 65» · «42%» · «Cheesecake de maracuyá» · «S/ 30» · «S/ 55» · «45%» · «Alfajores x12» · «S/ 9» · «S/ 18» · «50%»
- Agregar: «+ Agregar producto» · «Arrastra fotos de tus productos»
- Acciones: «Atrás» · «Continuar»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="06_onboarding_capital_metas"></a>
## 06_onboarding_capital_metas · Onboarding 3/4 · Capital y metas

**GUARDAR IMAGEN GENERADA COMO:** `06_onboarding_capital_metas.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Capturar capital disponible, presupuesto de marketing y meta de ventas: base de las recomendaciones de inversión.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Onboarding 3/4 · Capital y metas». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Encabezado»: barra de progreso con paso 3 activo. Textos visibles: "Paso 3 de 4 · Tu capital y tu meta".
Debajo, la zona «Campos»: tarjeta blanca con slider de presupuesto mensual, campo numérico de capital y selector de objetivo en tres tarjetas. Textos visibles: "Capital disponible para invertir", "S/ 1,500", "Presupuesto mensual para marketing", "S/ 300", "¿Qué quieres lograr primero?", "Mis primeras ventas", "Más clientes frecuentes", "Subir mi precio".
Luego, la zona «Ayuda»: caja índigo suave con ícono de información. Textos visibles: "Usamos estos datos solo para calcular cuánto te conviene invertir.".
Más abajo, la zona «Acciones»: botones al pie. Textos visibles: "Atrás", "Continuar".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Onboarding 3/4 · Capital y metas» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Encabezado** — barra de progreso con paso 3 activo.
2. **Campos** — tarjeta blanca con slider de presupuesto mensual, campo numérico de capital y selector de objetivo en tres tarjetas.
3. **Ayuda** — caja índigo suave con ícono de información.
4. **Acciones** — botones al pie.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Encabezado: «Paso 3 de 4 · Tu capital y tu meta»
- Campos: «Capital disponible para invertir» · «S/ 1,500» · «Presupuesto mensual para marketing» · «S/ 300» · «¿Qué quieres lograr primero?» · «Mis primeras ventas» · «Más clientes frecuentes» · «Subir mi precio»
- Ayuda: «Usamos estos datos solo para calcular cuánto te conviene invertir.»
- Acciones: «Atrás» · «Continuar»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="07_onboarding_competencia_zona"></a>
## 07_onboarding_competencia_zona · Onboarding 4/4 · Zona de competencia

**GUARDAR IMAGEN GENERADA COMO:** `07_onboarding_competencia_zona.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Definir el radio de escaneo de competencia cercana sobre un mapa.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Onboarding 4/4 · Zona de competencia». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Encabezado»: barra de progreso con paso 4 activo. Textos visibles: "Paso 4 de 4 · Tu zona".
Debajo, la zona «Mapa»: mapa urbano estilizado en tonos crema y gris claro, con un pin terracota central y un círculo índigo translúcido de radio. Textos visibles: "Radio de búsqueda", "2 km".
Luego, la zona «Panel lateral»: tarjeta derecha con slider de radio y casillas de fuentes a escanear. Textos visibles: "¿Qué analizamos?", "Negocios en mapas", "Reseñas públicas", "Precios publicados".
Más abajo, la zona «Acción final»: botón terracota grande. Textos visibles: "Generar mi plan".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Onboarding 4/4 · Zona de competencia» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Encabezado** — barra de progreso con paso 4 activo.
2. **Mapa** — mapa urbano estilizado en tonos crema y gris claro, con un pin terracota central y un círculo índigo translúcido de radio.
3. **Panel lateral** — tarjeta derecha con slider de radio y casillas de fuentes a escanear.
4. **Acción final** — botón terracota grande.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Encabezado: «Paso 4 de 4 · Tu zona»
- Mapa: «Radio de búsqueda» · «2 km»
- Panel lateral: «¿Qué analizamos?» · «Negocios en mapas» · «Reseñas públicas» · «Precios publicados»
- Acción final: «Generar mi plan»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="08_analisis_en_progreso"></a>
## 08_analisis_en_progreso · Análisis en progreso

**GUARDAR IMAGEN GENERADA COMO:** `08_analisis_en_progreso.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Mostrar el avance del escaneo y del análisis con IA (el proceso tarda; se comunica por etapas).

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Análisis en progreso». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Pantalla pública a ancho completo, sin barra lateral, sobre fondo crema #F7F6F2.
En la parte superior, la zona «Centro»: ilustración plana de una brújula girando sobre un mapa, título y barra de progreso al 65%. Textos visibles: "Estamos armando tu plan", "65%".
Debajo, la zona «Checklist de etapas»: lista vertical: dos etapas con check verde, una con spinner índigo y una en gris. Textos visibles: "Competencia encontrada: 14 negocios", "Reseñas analizadas", "Calculando tu posicionamiento…", "Redactando tu plan estratégico".
Luego, la zona «Nota»: texto pequeño gris. Textos visibles: "Puede tardar hasta 1 minuto. Puedes cerrar esta pestaña, te avisaremos.".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Análisis en progreso» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sin sidebar. Layout público a ancho completo, contenedor central máx. 1200 px.
1. **Centro** — ilustración plana de una brújula girando sobre un mapa, título y barra de progreso al 65%.
2. **Checklist de etapas** — lista vertical: dos etapas con check verde, una con spinner índigo y una en gris.
3. **Nota** — texto pequeño gris.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Centro: «Estamos armando tu plan» · «65%»
- Checklist de etapas: «Competencia encontrada: 14 negocios» · «Reseñas analizadas» · «Calculando tu posicionamiento…» · «Redactando tu plan estratégico»
- Nota: «Puede tardar hasta 1 minuto. Puedes cerrar esta pestaña, te avisaremos.»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="09_dashboard_emprendedor"></a>
## 09_dashboard_emprendedor · Dashboard del emprendedor

**GUARDAR IMAGEN GENERADA COMO:** `09_dashboard_emprendedor.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Resumen de un vistazo: posicionamiento, estado del plan, próximas acciones y presupuesto.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Dashboard del emprendedor». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Saludo»: título y subtítulo arriba del contenido. Textos visibles: "Hola, Dulce Mía", "Tu plan de diciembre está listo".
Debajo, la zona «KPIs»: fila de 4 tarjetas KPI con cifra grande y variación. Textos visibles: "Posición en tu zona", "Gama media", "Competidores cercanos", "14", "Acciones del plan", "3 de 8", "Presupuesto sugerido", "S/ 280/mes".
Luego, la zona «Bloque central»: a la izquierda mini mapa de posicionamiento (precio vs calidad percibida) con un punto terracota; a la derecha lista de próximas acciones con casillas. Textos visibles: "Tu posicionamiento", "Próximas acciones", "Lanzar combo navideño", "Publicar 3 fotos de producto", "Ajustar precio de alfajores".
Más abajo, la zona «Aliado sugerido»: tarjeta horizontal con etiqueta Patrocinado en gris. Textos visibles: "Patrocinado", "Foto de producto profesional · Estudio Lumen", "Ver aliado".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Dashboard del emprendedor» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Saludo** — título y subtítulo arriba del contenido.
2. **KPIs** — fila de 4 tarjetas KPI con cifra grande y variación.
3. **Bloque central** — a la izquierda mini mapa de posicionamiento (precio vs calidad percibida) con un punto terracota; a la derecha lista de próximas acciones con casillas.
4. **Aliado sugerido** — tarjeta horizontal con etiqueta Patrocinado en gris.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Saludo: «Hola, Dulce Mía» · «Tu plan de diciembre está listo»
- KPIs: «Posición en tu zona» · «Gama media» · «Competidores cercanos» · «14» · «Acciones del plan» · «3 de 8» · «Presupuesto sugerido» · «S/ 280/mes»
- Bloque central: «Tu posicionamiento» · «Próximas acciones» · «Lanzar combo navideño» · «Publicar 3 fotos de producto» · «Ajustar precio de alfajores»
- Aliado sugerido: «Patrocinado» · «Foto de producto profesional · Estudio Lumen» · «Ver aliado»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="10_radar_competencia"></a>
## 10_radar_competencia · Radar de competencia

**GUARDAR IMAGEN GENERADA COMO:** `10_radar_competencia.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Ver competidores cercanos clasificados por nivel de amenaza (rojo, ámbar, verde).

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Radar de competencia». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Filtros»: fila de chips y selector. Textos visibles: "Todos", "Amenaza alta", "Media", "Baja", "Radio: 2 km".
Debajo, la zona «Mapa»: 60% izquierdo: mapa estilizado con pins de colores rojo, ámbar y verde y el pin propio en terracota.
Luego, la zona «Lista»: 40% derecho: tarjetas de competidores con nombre, distancia, precio promedio, calificación y chip de amenaza. Textos visibles: "Pastelería La Abuela", "0.8 km", "S/ 70 prom.", "4.6 ★", "Amenaza alta", "Sweet Corner", "1.4 km", "S/ 48 prom.", "Media".
Más abajo, la zona «Leyenda»: pie con leyenda de colores. Textos visibles: "Rojo: compite directo en precio y producto".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Radar de competencia» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Filtros** — fila de chips y selector.
2. **Mapa** — 60% izquierdo: mapa estilizado con pins de colores rojo, ámbar y verde y el pin propio en terracota.
3. **Lista** — 40% derecho: tarjetas de competidores con nombre, distancia, precio promedio, calificación y chip de amenaza.
4. **Leyenda** — pie con leyenda de colores.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Filtros: «Todos» · «Amenaza alta» · «Media» · «Baja» · «Radio: 2 km»
- Lista: «Pastelería La Abuela» · «0.8 km» · «S/ 70 prom.» · «4.6 ★» · «Amenaza alta» · «Sweet Corner» · «1.4 km» · «S/ 48 prom.» · «Media»
- Leyenda: «Rojo: compite directo en precio y producto»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="11_mapa_posicionamiento"></a>
## 11_mapa_posicionamiento · Mapa de posicionamiento

**GUARDAR IMAGEN GENERADA COMO:** `11_mapa_posicionamiento.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Ubicar al negocio frente a la competencia en una matriz precio vs calidad percibida, como pidió el profesor.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Mapa de posicionamiento». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Gráfico principal»: matriz de dispersión grande con eje X Precio y eje Y Calidad percibida, cuatro cuadrantes rotulados, puntos grises para competidores y punto terracota grande para el negocio. Textos visibles: "Precio", "Calidad percibida", "Premium", "Valor", "Económico", "Riesgo", "Tú".
Debajo, la zona «Lectura de la IA»: tarjeta derecha índigo suave con ícono de chispa. Textos visibles: "Lectura de tu posición", "Estás en gama media con buena calidad percibida. Hay espacio para subir 8–12% el precio de tortas.".
Luego, la zona «Acción»: botón secundario. Textos visibles: "Ver cómo llegar a Premium".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Mapa de posicionamiento» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Gráfico principal** — matriz de dispersión grande con eje X Precio y eje Y Calidad percibida, cuatro cuadrantes rotulados, puntos grises para competidores y punto terracota grande para el negocio.
2. **Lectura de la IA** — tarjeta derecha índigo suave con ícono de chispa.
3. **Acción** — botón secundario.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Gráfico principal: «Precio» · «Calidad percibida» · «Premium» · «Valor» · «Económico» · «Riesgo» · «Tú»
- Lectura de la IA: «Lectura de tu posición» · «Estás en gama media con buena calidad percibida. Hay espacio para subir 8–12% el precio de tortas.»
- Acción: «Ver cómo llegar a Premium»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="12_analisis_4p"></a>
## 12_analisis_4p · Análisis 4P

**GUARDAR IMAGEN GENERADA COMO:** `12_analisis_4p.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Diagnóstico por Producto, Precio, Plaza y Promoción con hallazgos y una puntuación por P.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Análisis 4P». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Encabezado»: título y subtítulo. Textos visibles: "Análisis 4P", "Basado en 14 competidores y tu catálogo".
Debajo, la zona «Rejilla 2x2»: cuatro tarjetas iguales, cada una con ícono, nombre de la P, puntuación sobre 10 en una barra horizontal y dos hallazgos en viñetas. Textos visibles: "Producto", "7/10", "Tu cheesecake de maracuyá es único en tu zona", "Precio", "6/10", "Alfajores 20% por debajo del promedio", "Plaza", "5/10", "Solo vendes por WhatsApp; 9 de 14 competidores usan delivery", "Promoción", "4/10", "Publicas 1 vez por semana; el promedio es 4".
Luego, la zona «Acción»: botón terracota alineado a la derecha. Textos visibles: "Ver mi plan estratégico".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Análisis 4P» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Encabezado** — título y subtítulo.
2. **Rejilla 2x2** — cuatro tarjetas iguales, cada una con ícono, nombre de la P, puntuación sobre 10 en una barra horizontal y dos hallazgos en viñetas.
3. **Acción** — botón terracota alineado a la derecha.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Encabezado: «Análisis 4P» · «Basado en 14 competidores y tu catálogo»
- Rejilla 2x2: «Producto» · «7/10» · «Tu cheesecake de maracuyá es único en tu zona» · «Precio» · «6/10» · «Alfajores 20% por debajo del promedio» · «Plaza» · «5/10» · «Solo vendes por WhatsApp; 9 de 14 competidores usan delivery» · «Promoción» · «4/10» · «Publicas 1 vez por semana; el promedio es 4»
- Acción: «Ver mi plan estratégico»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="13_plan_estrategico"></a>
## 13_plan_estrategico · Plan estratégico generado

**GUARDAR IMAGEN GENERADA COMO:** `13_plan_estrategico.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Mostrar el plan automatizado: objetivo, estrategias por P, acciones con cronograma y responsable.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Plan estratégico generado». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Cabecera del plan»: tarjeta ancha con título, chip de estado y fecha. Textos visibles: "Plan estratégico · Diciembre", "Borrador", "Generado hoy".
Debajo, la zona «Objetivo»: bloque destacado con borde izquierdo terracota. Textos visibles: "Objetivo: conseguir 40 pedidos en 30 días".
Luego, la zona «Estrategias»: tres tarjetas en fila con etiqueta de P. Textos visibles: "Producto: destacar el cheesecake de maracuyá", "Precio: combo navideño S/ 85", "Plaza: activar delivery en 3 km".
Más abajo, la zona «Cronograma»: línea de tiempo horizontal de 4 semanas con acciones como barras de color. Textos visibles: "Semana 1", "Semana 2", "Semana 3", "Semana 4".
Al final, la zona «Barra de validación»: franja fija inferior blanca con pregunta y tres botones. Textos visibles: "¿Te parece este plan?", "Ajustar", "Regenerar", "Sí, aprobar plan".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Plan estratégico generado» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Cabecera del plan** — tarjeta ancha con título, chip de estado y fecha.
2. **Objetivo** — bloque destacado con borde izquierdo terracota.
3. **Estrategias** — tres tarjetas en fila con etiqueta de P.
4. **Cronograma** — línea de tiempo horizontal de 4 semanas con acciones como barras de color.
5. **Barra de validación** — franja fija inferior blanca con pregunta y tres botones.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Cabecera del plan: «Plan estratégico · Diciembre» · «Borrador» · «Generado hoy»
- Objetivo: «Objetivo: conseguir 40 pedidos en 30 días»
- Estrategias: «Producto: destacar el cheesecake de maracuyá» · «Precio: combo navideño S/ 85» · «Plaza: activar delivery en 3 km»
- Cronograma: «Semana 1» · «Semana 2» · «Semana 3» · «Semana 4»
- Barra de validación: «¿Te parece este plan?» · «Ajustar» · «Regenerar» · «Sí, aprobar plan»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="14_ajuste_plan"></a>
## 14_ajuste_plan · Ajuste del plan (ciclo de validación)

**GUARDAR IMAGEN GENERADA COMO:** `14_ajuste_plan.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Panel lateral para pedir cambios al plan en lenguaje simple: implementa el ciclo «¿te parece? sí/no» del profesor.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Ajuste del plan (ciclo de validación)». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Es una superposición: la pantalla de fondo se ve atenuada y desenfocada levemente, y el elemento principal flota encima con sombra suave.
En la parte superior, la zona «Fondo»: la pantalla del plan estratégico atenuada con capa oscura al 40%.
Debajo, la zona «Panel lateral derecho»: panel blanco de 480 px con título, chips de ajustes rápidos y un área de texto. Textos visibles: "Ajustar mi plan", "Menos presupuesto", "Más rápido", "Sin delivery", "Otro objetivo", "Cuéntanos qué cambiarías", "Prefiero enfocarme en ferias, no en delivery".
Luego, la zona «Acciones»: botones al pie del panel. Textos visibles: "Cancelar", "Aplicar cambios".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Ajuste del plan (ciclo de validación)» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Capa base: pantalla de origen atenuada (overlay #1C1B29 al 40%).
- Capa superior: componente flotante con sombra 0 8px 24px rgba(28,27,41,0.12).
1. **Fondo** — la pantalla del plan estratégico atenuada con capa oscura al 40%.
2. **Panel lateral derecho** — panel blanco de 480 px con título, chips de ajustes rápidos y un área de texto.
3. **Acciones** — botones al pie del panel.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Panel lateral derecho: «Ajustar mi plan» · «Menos presupuesto» · «Más rápido» · «Sin delivery» · «Otro objetivo» · «Cuéntanos qué cambiarías» · «Prefiero enfocarme en ferias, no en delivery»
- Acciones: «Cancelar» · «Aplicar cambios»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="15_recomendacion_inversion"></a>
## 15_recomendacion_inversion · Recomendación de inversión

**GUARDAR IMAGEN GENERADA COMO:** `15_recomendacion_inversion.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Decir cuánto invertir y en qué, según el capital declarado, con retorno estimado.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Recomendación de inversión». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Resumen»: tarjeta ancha con cifra grande y comparación con el capital. Textos visibles: "Invierte S/ 280 este mes", "19% de tu capital disponible".
Debajo, la zona «Distribución»: gráfico de dona a la izquierda con 4 segmentos y leyenda a la derecha. Textos visibles: "Anuncios en Instagram · S/ 120", "Fotos de producto · S/ 80", "Muestras gratis · S/ 50", "Delivery · S/ 30".
Luego, la zona «Proyección»: tarjeta con gráfico de barras pequeño de 4 semanas y texto de retorno. Textos visibles: "Retorno estimado", "S/ 650 – S/ 900 en ventas adicionales".
Más abajo, la zona «Advertencia»: caja ámbar con ícono. Textos visibles: "Estimación referencial. Ajusta según tus resultados reales.".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Recomendación de inversión» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Resumen** — tarjeta ancha con cifra grande y comparación con el capital.
2. **Distribución** — gráfico de dona a la izquierda con 4 segmentos y leyenda a la derecha.
3. **Proyección** — tarjeta con gráfico de barras pequeño de 4 semanas y texto de retorno.
4. **Advertencia** — caja ámbar con ícono.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Resumen: «Invierte S/ 280 este mes» · «19% de tu capital disponible»
- Distribución: «Anuncios en Instagram · S/ 120» · «Fotos de producto · S/ 80» · «Muestras gratis · S/ 50» · «Delivery · S/ 30»
- Proyección: «Retorno estimado» · «S/ 650 – S/ 900 en ventas adicionales»
- Advertencia: «Estimación referencial. Ajusta según tus resultados reales.»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="16_promociones_sugeridas"></a>
## 16_promociones_sugeridas · Promociones sugeridas

**GUARDAR IMAGEN GENERADA COMO:** `16_promociones_sugeridas.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Listar promociones concretas derivadas del análisis de competencia y reseñas.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Promociones sugeridas». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Filtros»: pestañas. Textos visibles: "Todas", "Por precio", "Por temporada", "Para clientes nuevos".
Debajo, la zona «Tarjetas»: rejilla de 3 tarjetas con foto de producto arriba, título, porqué, costo estimado y botón. Textos visibles: "Combo navideño", "3 competidores no tienen combo", "Costo: S/ 40", "Agregar al plan", "2x1 en alfajores los martes", "Día con menos pedidos en tu zona", "Muestra gratis en feria", "Clientes de La Abuela se quejan de demora".
Luego, la zona «Pie»: texto pequeño. Textos visibles: "Sugerencias generadas con IA a partir de reseñas públicas.".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Promociones sugeridas» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Filtros** — pestañas.
2. **Tarjetas** — rejilla de 3 tarjetas con foto de producto arriba, título, porqué, costo estimado y botón.
3. **Pie** — texto pequeño.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Filtros: «Todas» · «Por precio» · «Por temporada» · «Para clientes nuevos»
- Tarjetas: «Combo navideño» · «3 competidores no tienen combo» · «Costo: S/ 40» · «Agregar al plan» · «2x1 en alfajores los martes» · «Día con menos pedidos en tu zona» · «Muestra gratis en feria» · «Clientes de La Abuela se quejan de demora»
- Pie: «Sugerencias generadas con IA a partir de reseñas públicas.»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="17_marketplace_aliados"></a>
## 17_marketplace_aliados · Marketplace de aliados

**GUARDAR IMAGEN GENERADA COMO:** `17_marketplace_aliados.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Conectar al emprendedor con proveedores de servicios (modelo de comisión) y mostrar anuncios patrocinados.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Marketplace de aliados». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Buscador»: barra de búsqueda y chips de categorías. Textos visibles: "Busca un servicio", "Fotografía", "Diseño", "Delivery", "Empaques", "Imprenta".
Debajo, la zona «Destacado»: tarjeta ancha con borde terracota y etiqueta. Textos visibles: "Patrocinado", "Empaques Kraft Lima", "10% de descuento para usuarios Rumbo".
Luego, la zona «Rejilla»: 6 tarjetas de aliados con logo circular, nombre, categoría, calificación, precio desde y botón. Textos visibles: "Estudio Lumen", "Fotografía", "4.8 ★", "Desde S/ 80", "Solicitar cotización", "Moto Express", "Delivery", "Desde S/ 6".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Marketplace de aliados» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Buscador** — barra de búsqueda y chips de categorías.
2. **Destacado** — tarjeta ancha con borde terracota y etiqueta.
3. **Rejilla** — 6 tarjetas de aliados con logo circular, nombre, categoría, calificación, precio desde y botón.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Buscador: «Busca un servicio» · «Fotografía» · «Diseño» · «Delivery» · «Empaques» · «Imprenta»
- Destacado: «Patrocinado» · «Empaques Kraft Lima» · «10% de descuento para usuarios Rumbo»
- Rejilla: «Estudio Lumen» · «Fotografía» · «4.8 ★» · «Desde S/ 80» · «Solicitar cotización» · «Moto Express» · «Delivery» · «Desde S/ 6»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="18_solicitud_cotizacion"></a>
## 18_solicitud_cotizacion · Solicitud de cotización

**GUARDAR IMAGEN GENERADA COMO:** `18_solicitud_cotizacion.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Modal para pedir cotización a un aliado; la contratación genera comisión para la plataforma.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Solicitud de cotización». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: Es una superposición: la pantalla de fondo se ve atenuada y desenfocada levemente, y el elemento principal flota encima con sombra suave.
En la parte superior, la zona «Fondo»: marketplace atenuado.
Debajo, la zona «Modal»: modal blanco centrado de 560 px con encabezado del aliado, campos y resumen. Textos visibles: "Solicitar cotización a Estudio Lumen", "¿Qué necesitas?", "Sesión de fotos para 8 productos", "Fecha deseada", "15/12/2026", "Presupuesto aproximado", "S/ 150".
Luego, la zona «Acciones»: botones al pie. Textos visibles: "Cancelar", "Enviar solicitud".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Solicitud de cotización» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Capa base: pantalla de origen atenuada (overlay #1C1B29 al 40%).
- Capa superior: componente flotante con sombra 0 8px 24px rgba(28,27,41,0.12).
1. **Fondo** — marketplace atenuado.
2. **Modal** — modal blanco centrado de 560 px con encabezado del aliado, campos y resumen.
3. **Acciones** — botones al pie.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Modal: «Solicitar cotización a Estudio Lumen» · «¿Qué necesitas?» · «Sesión de fotos para 8 productos» · «Fecha deseada» · «15/12/2026» · «Presupuesto aproximado» · «S/ 150»
- Acciones: «Cancelar» · «Enviar solicitud»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="19_seguimiento_metricas"></a>
## 19_seguimiento_metricas · Seguimiento de resultados

**GUARDAR IMAGEN GENERADA COMO:** `19_seguimiento_metricas.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Registrar ventas y comparar contra la meta del plan para cerrar el ciclo y reajustar.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Seguimiento de resultados». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «KPIs»: fila de 3 tarjetas. Textos visibles: "Pedidos", "26 / 40", "Ventas", "S/ 1,640", "Inversión usada", "S/ 190 / 280".
Debajo, la zona «Gráfico»: gráfico de líneas grande: línea índigo real vs línea punteada gris de meta, 4 semanas. Textos visibles: "Real", "Meta".
Luego, la zona «Registro rápido»: tarjeta lateral con campos y botón. Textos visibles: "Registrar venta", "Producto", "Monto", "Guardar".
Más abajo, la zona «Sugerencia»: caja menta con ícono. Textos visibles: "Vas al 65% de tu meta. Refuerza el combo navideño esta semana.".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Seguimiento de resultados» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **KPIs** — fila de 3 tarjetas.
2. **Gráfico** — gráfico de líneas grande: línea índigo real vs línea punteada gris de meta, 4 semanas.
3. **Registro rápido** — tarjeta lateral con campos y botón.
4. **Sugerencia** — caja menta con ícono.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- KPIs: «Pedidos» · «26 / 40» · «Ventas» · «S/ 1,640» · «Inversión usada» · «S/ 190 / 280»
- Gráfico: «Real» · «Meta»
- Registro rápido: «Registrar venta» · «Producto» · «Monto» · «Guardar»
- Sugerencia: «Vas al 65% de tu meta. Refuerza el combo navideño esta semana.»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="20_panel_aliado"></a>
## 20_panel_aliado · Panel del aliado

**GUARDAR IMAGEN GENERADA COMO:** `20_panel_aliado.png`  
**Rol:** Aliado  
**Objetivo UX:** Que el proveedor vea solicitudes recibidas, ingresos y estado de sus anuncios.

> Nota: Monto de comisión de ejemplo; el % se valida en la Iteración 1A.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Panel del aliado». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" y el chip "Aliado", y el menú: "Inicio", "Solicitudes", "Mis servicios", "Anuncios", "Pagos", "Configuración". Arriba, barra blanca de 64 px con el título de la sección. Contenido sobre fondo crema #F7F6F2.
En la parte superior, la zona «KPIs»: fila de 4 tarjetas. Textos visibles: "Solicitudes nuevas", "5", "Trabajos cerrados", "12", "Ingresos del mes", "S/ 2,340", "Comisión Rumbo", "S/ 234".
Debajo, la zona «Tabla»: tabla de solicitudes con estado en chips de color. Textos visibles: "Cliente", "Servicio", "Fecha", "Estado", "Dulce Mía Repostería", "Sesión de fotos", "15/12", "Pendiente", "Responder".
Luego, la zona «Anuncio activo»: tarjeta lateral con métricas. Textos visibles: "Tu anuncio", "1,204 impresiones", "38 clics", "Crear anuncio".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Panel del aliado» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar aliado (248 px, #2D2A6E): logo "Rumbo" + chip "Aliado"; ítems "Inicio", "Solicitudes", "Mis servicios", "Anuncios", "Pagos", "Configuración".
- Topbar 64 px blanca con título de sección.
1. **KPIs** — fila de 4 tarjetas.
2. **Tabla** — tabla de solicitudes con estado en chips de color.
3. **Anuncio activo** — tarjeta lateral con métricas.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- KPIs: «Solicitudes nuevas» · «5» · «Trabajos cerrados» · «12» · «Ingresos del mes» · «S/ 2,340» · «Comisión Rumbo» · «S/ 234»
- Tabla: «Cliente» · «Servicio» · «Fecha» · «Estado» · «Dulce Mía Repostería» · «Sesión de fotos» · «15/12» · «Pendiente» · «Responder»
- Anuncio activo: «Tu anuncio» · «1,204 impresiones» · «38 clics» · «Crear anuncio»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="21_crear_anuncio"></a>
## 21_crear_anuncio · Crear anuncio patrocinado

**GUARDAR IMAGEN GENERADA COMO:** `21_crear_anuncio.png`  
**Rol:** Aliado  
**Objetivo UX:** Formulario para que el aliado compre visibilidad dentro de la app (modelo de anuncios).

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Crear anuncio patrocinado». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" y el chip "Aliado", y el menú: "Inicio", "Solicitudes", "Mis servicios", "Anuncios", "Pagos", "Configuración". Arriba, barra blanca de 64 px con el título de la sección. Contenido sobre fondo crema #F7F6F2.
En la parte superior, la zona «Formulario»: columna izquierda con campos. Textos visibles: "Crear anuncio", "Título del anuncio", "Fotos de producto profesionales", "Público", "Repostería · Lima Norte", "Duración", "7 días", "Presupuesto", "S/ 50".
Debajo, la zona «Vista previa»: columna derecha mostrando cómo se verá la tarjeta Patrocinado dentro del dashboard del emprendedor. Textos visibles: "Vista previa", "Patrocinado".
Luego, la zona «Acciones»: botones al pie. Textos visibles: "Guardar borrador", "Pagar y publicar".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Crear anuncio patrocinado» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar aliado (248 px, #2D2A6E): logo "Rumbo" + chip "Aliado"; ítems "Inicio", "Solicitudes", "Mis servicios", "Anuncios", "Pagos", "Configuración".
- Topbar 64 px blanca con título de sección.
1. **Formulario** — columna izquierda con campos.
2. **Vista previa** — columna derecha mostrando cómo se verá la tarjeta Patrocinado dentro del dashboard del emprendedor.
3. **Acciones** — botones al pie.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Formulario: «Crear anuncio» · «Título del anuncio» · «Fotos de producto profesionales» · «Público» · «Repostería · Lima Norte» · «Duración» · «7 días» · «Presupuesto» · «S/ 50»
- Vista previa: «Vista previa» · «Patrocinado»
- Acciones: «Guardar borrador» · «Pagar y publicar»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="22_panel_admin"></a>
## 22_panel_admin · Panel de administración

**GUARDAR IMAGEN GENERADA COMO:** `22_panel_admin.png`  
**Rol:** Administrador  
**Objetivo UX:** Supervisar usuarios, comisiones, anuncios y telemetría técnica (base de la Matriz de Métricas, Bloque A).

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Panel de administración». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, barra lateral fija de 248 px en #1C1B29 (casi negro) con el logotipo "Rumbo Admin" y el menú: "Resumen", "Usuarios", "Aliados", "Anuncios", "Comisiones", "Telemetría". Arriba, barra blanca de 64 px. Contenido sobre fondo crema #F7F6F2.
En la parte superior, la zona «KPIs»: fila de 4 tarjetas. Textos visibles: "Emprendedores activos", "128", "Planes generados", "214", "Comisiones del mes", "S/ 1,870", "Latencia p95", "820 ms".
Debajo, la zona «Embudo»: gráfico de embudo horizontal. Textos visibles: "Registro", "Onboarding completo", "Plan generado", "Plan aprobado", "Aliado contratado".
Luego, la zona «Tablas»: dos tablas lado a lado. Textos visibles: "Últimos usuarios", "Anuncios por aprobar", "Aprobar", "Rechazar".
Más abajo, la zona «Salud técnica»: tarjeta pequeña con chips. Textos visibles: "Errores 5xx: 0.4%", "API IA: operativa".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Panel de administración» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar admin (248 px, #1C1B29): logo "Rumbo Admin"; ítems "Resumen", "Usuarios", "Aliados", "Anuncios", "Comisiones", "Telemetría".
- Topbar 64 px blanca.
1. **KPIs** — fila de 4 tarjetas.
2. **Embudo** — gráfico de embudo horizontal.
3. **Tablas** — dos tablas lado a lado.
4. **Salud técnica** — tarjeta pequeña con chips.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- KPIs: «Emprendedores activos» · «128» · «Planes generados» · «214» · «Comisiones del mes» · «S/ 1,870» · «Latencia p95» · «820 ms»
- Embudo: «Registro» · «Onboarding completo» · «Plan generado» · «Plan aprobado» · «Aliado contratado»
- Tablas: «Últimos usuarios» · «Anuncios por aprobar» · «Aprobar» · «Rechazar»
- Salud técnica: «Errores 5xx: 0.4%» · «API IA: operativa»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="23_configuracion_cuenta"></a>
## 23_configuracion_cuenta · Configuración de cuenta

**GUARDAR IMAGEN GENERADA COMO:** `23_configuracion_cuenta.png`  
**Rol:** Emprendedor · Aliado  
**Objetivo UX:** Editar perfil, negocio, plan de suscripción, notificaciones y privacidad.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Configuración de cuenta». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Pestañas»: pestañas horizontales. Textos visibles: "Perfil", "Mi negocio", "Suscripción", "Notificaciones", "Privacidad".
Debajo, la zona «Formulario»: pestaña Mi negocio activa con campos en dos columnas. Textos visibles: "Nombre del negocio", "Dulce Mía Repostería", "Distrito", "Los Olivos", "Capital disponible", "S/ 1,500".
Luego, la zona «Zona de riesgo»: tarjeta con borde rojo al final. Textos visibles: "Eliminar cuenta", "Esta acción no se puede deshacer.".
Más abajo, la zona «Acción»: botón índigo. Textos visibles: "Guardar cambios".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Configuración de cuenta» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Pestañas** — pestañas horizontales.
2. **Formulario** — pestaña Mi negocio activa con campos en dos columnas.
3. **Zona de riesgo** — tarjeta con borde rojo al final.
4. **Acción** — botón índigo.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Pestañas: «Perfil» · «Mi negocio» · «Suscripción» · «Notificaciones» · «Privacidad»
- Formulario: «Nombre del negocio» · «Dulce Mía Repostería» · «Distrito» · «Los Olivos» · «Capital disponible» · «S/ 1,500»
- Zona de riesgo: «Eliminar cuenta» · «Esta acción no se puede deshacer.»
- Acción: «Guardar cambios»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="24_estado_vacio_sin_plan"></a>
## 24_estado_vacio_sin_plan · Estado vacío · Sin plan

**GUARDAR IMAGEN GENERADA COMO:** `24_estado_vacio_sin_plan.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Guiar al usuario que aún no completó el onboarding.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Estado vacío · Sin plan». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Centro»: ilustración plana de una brújula sobre un mapa en blanco, título, texto y botón. Textos visibles: "Aún no tienes un plan", "Completa 4 pasos y en minutos tendrás tu plan estratégico.", "Empezar ahora".
Debajo, la zona «Progreso»: indicador pequeño debajo. Textos visibles: "Llevas 1 de 4 pasos".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Estado vacío · Sin plan» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Centro** — ilustración plana de una brújula sobre un mapa en blanco, título, texto y botón.
2. **Progreso** — indicador pequeño debajo.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Centro: «Aún no tienes un plan» · «Completa 4 pasos y en minutos tendrás tu plan estratégico.» · «Empezar ahora»
- Progreso: «Llevas 1 de 4 pasos»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```


---

<a id="25_estado_error"></a>
## 25_estado_error · Estado de error

**GUARDAR IMAGEN GENERADA COMO:** `25_estado_error.png`  
**Rol:** Todos  
**Objetivo UX:** Comunicar un fallo del análisis o de conexión con salida clara.

### Prompt para Gemini

```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Estado de error». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Centro»: ilustración plana de una brújula con la aguja rota, título, explicación y dos botones. Textos visibles: "No pudimos terminar tu análisis", "El servicio de búsqueda no respondió. Tus datos están guardados.", "Reintentar", "Volver al inicio".
Debajo, la zona «Detalle»: texto pequeño gris. Textos visibles: "Código de error: ANL-504".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT

```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Estado de error» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
- Sidebar emprendedor (248 px, #2D2A6E): logo "Rumbo"; ítems "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" + avatar "Dulce Mía". Ítem activo: fondo #ECEBFA.
- Topbar 64 px blanca: título de sección, buscador, campana, chip "Plan Básico".
1. **Centro** — ilustración plana de una brújula con la aguja rota, título, explicación y dos botones.
2. **Detalle** — texto pequeño gris.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Centro: «No pudimos terminar tu análisis» · «El servicio de búsqueda no respondió. Tus datos están guardados.» · «Reintentar» · «Volver al inicio»
- Detalle: «Código de error: ANL-504»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```
