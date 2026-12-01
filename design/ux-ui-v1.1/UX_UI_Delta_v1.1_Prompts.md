# Delta UX/UI v1.1 · Exportar plan como megaprompt

Proyecto **Rumbo** · Reconciliación sobre UX/UI v1 · Estado: **pantallas listas, pendiente de VISTO BUENO**.

> Las imágenes `13_plan_estrategico.png` (v1.1) y `26_exportar_plan_megaprompt.png` ya no se generan con IA: se renderizaron desde HTML (`fuente/render/`) replicando el estilo de las pantallas aprobadas. Los prompts de abajo quedan como respaldo.
> La versión anterior de la 13 está en `design/ux-ui-v1/pantallas_reemplazadas/`.

## Qué cambia
| Tipo | Pantalla | Cambio |
|---|---|---|
| Nueva | `26_exportar_plan_megaprompt` | Exporta el plan aprobado como megaprompt (copiar o descargar `.md`). |
| Ajuste | `13_plan_estrategico` | Se agrega el botón «Exportar megaprompt» en la cabecera. |
| Sin cambio | 01–12, 14–25 | Se mantienen las imágenes aprobadas. |

Flujo nuevo: `13 Plan estratégico → 26 Exportar megaprompt → (otra IA)`.

## Referencias visuales
Las imágenes oficiales v1 están en `Rumbo_25_pantallas_ChatGPT/`. Para el delta, adjunta como referencia `09_dashboard_emprendedor.png` y `13_plan_estrategico.png`.

---

## 26_exportar_plan_megaprompt · Exportar plan como megaprompt

**GUARDAR IMAGEN GENERADA COMO:** `26_exportar_plan_megaprompt.png`  
**Rol:** Emprendedor  
**Objetivo UX:** Convertir el plan estratégico aprobado en un megaprompt estructurado que sirva de insumo a otra IA (por ejemplo, la herramienta de contenido de otro equipo).

### Prompt para Gemini
```text
Genera una captura de pantalla de alta fidelidad de la interfaz web de escritorio de "Rumbo", una plataforma que crea planes de marketing automatizados para pequeños emprendedores de repostería en Lima. La pantalla es «Exportar plan como megaprompt». Estética UI limpia y moderna, estilo diseño plano tipo SaaS, sin perspectiva ni mockup de dispositivo: la interfaz ocupa todo el encuadre, vista frontal.

Iluminación: luz de interfaz uniforme y neutra, sin reflejos ni brillos; solo sombras muy suaves bajo las tarjetas blancas. Colores: índigo #2D2A6E como color principal, terracota #C2410C para el botón de acción principal, menta #1F8A70 para indicadores positivos, ámbar #F5A524 para alertas, rojo #D93A3F para errores, fondo crema #F7F6F2 y tarjetas blancas con borde fino #E4E2DA y esquinas redondeadas de 12 px. Tipografía sans-serif geométrica (estilo Plus Jakarta Sans para títulos e Inter para el resto), texto oscuro #1C1B29. Íconos de línea finos y redondeados.

Composición, de arriba hacia abajo y de izquierda a derecha: A la izquierda, una barra lateral fija de 248 px en Índigo #2D2A6E con el logotipo "Rumbo" (ícono de brújula en terracota + palabra en blanco) arriba; menú vertical con íconos de línea blancos y estos ítems: "Inicio", "Radar", "Posicionamiento", "Análisis 4P", "Plan estratégico", "Inversión", "Promociones", "Aliados", "Métricas"; abajo "Configuración" y el avatar circular con "Dulce Mía". El ítem activo del menú tiene fondo Índigo suave y texto índigo. Arriba del área de contenido, barra superior blanca de 64 px con el título de la sección a la izquierda, a la derecha un buscador corto, campana de notificaciones y el chip "Plan Básico". El área de contenido tiene fondo crema #F7F6F2.
En la parte superior, la zona «Encabezado»: título, subtítulo y chip verde de estado a la derecha. Textos visibles: "Exportar como megaprompt", "Lleva tu plan a cualquier IA para crear contenido, anuncios o un plan de acción detallado", "Plan aprobado".
Debajo, la zona «Configuración»: columna izquierda de 4/12: tarjeta con selector de IA destino en cuatro chips (Genérico activo), lista de casillas marcadas de secciones a incluir y selector de tarea. Textos visibles: "IA de destino", "Genérico", "ChatGPT", "Gemini", "Claude", "Secciones a incluir", "Perfil del negocio", "Posicionamiento", "Análisis 4P", "Plan y cronograma", "Presupuesto", "¿Qué le pedirás a la IA?", "Crear calendario de publicaciones".
Luego, la zona «Vista previa»: columna derecha de 8/12: tarjeta con fondo #1C1B29 y texto monoespaciado claro, mostrando el inicio de un megaprompt con encabezados en terracota y contador de palabras arriba a la derecha. Textos visibles: "Vista previa", "1,240 palabras", "# ROL", "Actúa como estratega de marketing para microemprendedores.", "# CONTEXTO DEL NEGOCIO", "Dulce Mía Repostería · Los Olivos, Lima · Gama media", "# PLAN APROBADO", "Objetivo: 40 pedidos en 30 días".
Más abajo, la zona «Acciones»: fila de botones bajo la vista previa: dos secundarios y uno terracota, más un enlace de historial. Textos visibles: "Copiar al portapapeles", "Descargar .md", "Generar megaprompt", "Ver exportaciones anteriores".
Al final, la zona «Aviso»: caja índigo suave con ícono de candado. Textos visibles: "No incluimos datos personales ni de contacto en el megaprompt.".

Todo el texto de la interfaz va en español, nítido, legible y escrito exactamente como aparece entre comillas; no agregues texto de relleno, lorem ipsum ni palabras inventadas. Las monedas se muestran como "S/". Mantén espacios amplios entre bloques y alineación a una rejilla de 12 columnas.

Relación de aspecto 16:9, resolución 1920x1080.
```

### Prompt para ChatGPT
```text
[ROL VISUAL]
Actúa como diseñador UI senior. Entrega UNA imagen: screenshot plano y frontal de la pantalla «Exportar plan como megaprompt» de la web app "Rumbo" (planes de marketing automatizados para microemprendedores de repostería). Calidad de entrega a cliente, lista para prototipo en Figma.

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
1. **Encabezado** — título, subtítulo y chip verde de estado a la derecha.
2. **Configuración** — columna izquierda de 4/12: tarjeta con selector de IA destino en cuatro chips (Genérico activo), lista de casillas marcadas de secciones a incluir y selector de tarea.
3. **Vista previa** — columna derecha de 8/12: tarjeta con fondo #1C1B29 y texto monoespaciado claro, mostrando el inicio de un megaprompt con encabezados en terracota y contador de palabras arriba a la derecha.
4. **Acciones** — fila de botones bajo la vista previa: dos secundarios y uno terracota, más un enlace de historial.
5. **Aviso** — caja índigo suave con ícono de candado.

[COMPONENTES Y COPY EXACTO]
Renderiza cada texto letra por letra, en español, con tildes correctas. No traduzcas ni resumas.
- Encabezado: «Exportar como megaprompt» · «Lleva tu plan a cualquier IA para crear contenido, anuncios o un plan de acción detallado» · «Plan aprobado»
- Configuración: «IA de destino» · «Genérico» · «ChatGPT» · «Gemini» · «Claude» · «Secciones a incluir» · «Perfil del negocio» · «Posicionamiento» · «Análisis 4P» · «Plan y cronograma» · «Presupuesto» · «¿Qué le pedirás a la IA?» · «Crear calendario de publicaciones»
- Vista previa: «Vista previa» · «1,240 palabras» · «# ROL» · «Actúa como estratega de marketing para microemprendedores.» · «# CONTEXTO DEL NEGOCIO» · «Dulce Mía Repostería · Los Olivos, Lima · Gama media» · «# PLAN APROBADO» · «Objetivo: 40 pedidos en 30 días»
- Acciones: «Copiar al portapapeles» · «Descargar .md» · «Generar megaprompt» · «Ver exportaciones anteriores»
- Aviso: «No incluimos datos personales ni de contacto en el megaprompt.»

[RESTRICCIONES NEGATIVAS]
- NO lorem ipsum, NO texto inventado, NO palabras deformadas.
- NO perspectiva 3D, NO degradados intensos, NO sombras duras, NO glassmorphism.
- NO fotos de personas; solo fotos de postres si la sección lo indica.
- NO logotipos de marcas reales. NO cambiar la paleta.

[CONTINUIDAD]
Genera en el MISMO chat donde creaste `01_landing.png`, o adjunta esa imagen y `09_dashboard_emprendedor.png`. Indica: «Mantén exactamente el mismo sistema visual de las imágenes anteriores».
```

---

## 13_plan_estrategico · Ajuste (edición de la imagen existente)

**GUARDAR IMAGEN EDITADA COMO:** `13_plan_estrategico.png` (reemplaza la v1)

### Prompt para Gemini
```text
Edita la imagen adjunta `13_plan_estrategico.png` sin cambiar nada más que lo siguiente:
1. En la tarjeta de cabecera, a la izquierda del chip "Borrador", agrega un botón secundario con borde índigo #2D2A6E, fondo blanco, radio 8 px, ícono de línea de "compartir" y el texto "Exportar megaprompt".
2. Mantén idénticos la barra lateral, los colores, las tipografías, las tarjetas, el cronograma y la barra inferior «¿Te parece este plan?».
Texto en español, nítido y exacto. Relación de aspecto 16:9, 1920x1080.
```

### Prompt para ChatGPT
```text
[ROL VISUAL]
Edición puntual de una pantalla existente. Adjunta `13_plan_estrategico.png`.

[CAMBIO ÚNICO]
- Zona: tarjeta de cabecera del plan, a la izquierda del chip «Borrador».
- Agregar: botón secundario (borde 1px #2D2A6E, fondo #FFFFFF, radio 8px, alto 40px, ícono Lucide "share" 16px) con el texto exacto «Exportar megaprompt».

[RESTRICCIONES NEGATIVAS]
- NO cambiar ningún otro elemento, color, texto ni posición.
- NO regenerar la pantalla completa; conservar 1920x1080, 16:9.
```
