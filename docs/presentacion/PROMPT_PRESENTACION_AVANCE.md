# Prompt para la presentación del avance de Rumbo (PPT)

**Cómo usarlo:**
1. Copia todo lo que está dentro del bloque de abajo y pégalo en ChatGPT, Gemini o Claude.
2. Adjunta las capturas de `Rumbo_capturas_pantallas.zip` (carpeta `capturas/`). Si la IA no acepta tantas imágenes, adjunta al menos 04, 05, 08, 09, 10, 11, 12 y 99.
3. Pide el archivo **.pptx**.
4. Durante la exposición, abre `Rumbo_prototipo_avance.html` en el navegador para la demo en vivo. Funciona sin internet y sin Docker.
   - Flechas ← →: cambian de pantalla.
   - Tecla **H**: oculta o muestra la barra del presentador.

---

```text
Actúa como diseñador de presentaciones académicas y consultor de producto. Crea una presentación en PowerPoint (.pptx)
de 16 a 18 diapositivas, en español neutro, para el AVANCE del proyecto final del curso «Desarrollo Adaptativo e
Integrado» (Ingeniería de Sistemas, UNI, Lima). La exposición dura 10 a 12 minutos y la hacen 3 integrantes.

OBJETIVO DE LA PRESENTACIÓN
Mostrar que corregimos todo lo que el profesor observó en la exposición anterior y que el producto ya funciona.
En la exposición anterior el profesor dijo, en resumen:
1. «¿Qué valor le vas a dar a ese negocio?»: no veía el valor ni el enfoque de negocio.
2. Que nos concentremos en un PLAN ESTRATÉGICO AUTOMATIZADO con buen POSICIONAMIENTO: analizar al emprendedor,
   su competencia, PRECIO, PRODUCTO, PLAZA y PROMOCIÓN (las 4P), y recomendar CUÁNTO INVERTIR según su CAPITAL.
   Que el usuario haga poco: el sistema recoge datos, filtra, propone y pregunta «¿te parece? sí / no», y vuelve
   a iterar.
3. Que los reels o contenido para redes NO son nuestro foco (los hace otro grupo); no integrarlo.
4. «No he visto que estén aplicando ágil en toda su extensión»: no vio división de tareas, historias de usuario,
   stakeholders, procesos de negocio ni métricas («¿cómo mides?»).
5. Que el mercado peruano es muy informal (cerca de 75%) y ese bloque de emprendedores es el valor del negocio.
Cada diapositiva que responde a una observación debe llevar una etiqueta pequeña arriba a la derecha:
«Respuesta a la observación N».

IDENTIDAD VISUAL (obligatoria)
- Nombre del producto: Rumbo. Logo: una brújula (círculo con aguja) en terracota junto a la palabra «Rumbo».
- Colores: indigo #2D2A6E (títulos y fondos oscuros), terracota #C2410C (acentos y botones), menta #1F8A70
  (éxito / aprobado), ámbar #F5A524 (advertencia), rojo #D93A3F (alerta), crema #F7F6F2 (fondo claro),
  arena #E4E2DA (bordes), texto #1C1B29 y texto secundario #5E5C6E.
- Tipografía: títulos en Plus Jakarta Sans (o Segoe UI Bold); cuerpo en Inter (o Segoe UI).
- Estilo: limpio, mucho espacio en blanco, esquinas redondeadas, tarjetas con borde fino. Nada de clip art ni
  fotos de stock genéricas. Máximo 6 líneas de texto por diapositiva; el detalle va en las notas del orador.
- Usa las capturas que adjunto tal cual, dentro de un marco de navegador o de laptop. No las redibujes.

ESTRUCTURA (una diapositiva por punto)

1. Portada. «Rumbo: tu plan de marketing, listo en minutos». Subtítulo: «Plan estratégico automatizado para
   microemprendedores · Avance del proyecto final». Curso, fecha, integrantes: Giancarlo Aguirre (Product Owner,
   backend), César Dionicio (frontend y UX), Ernesto Salazar (IA, métricas y documentación).

2. Qué cambió desde la exposición anterior (Respuesta a las observaciones 1 a 5). Tabla de 2 columnas:
   «Observación del profesor» | «Qué hicimos». Filas:
   - Valor no claro → propuesta de valor con lienzo y comparación contra alternativas.
   - Foco en reels → el foco es el plan estratégico automatizado; los reels quedan fuera (lo hace otro grupo).
     Rumbo le entrega a ese grupo un «megaprompt» exportable.
   - Faltaba ágil → backlog de 27 historias INVEST con Gherkin, épicas, stakeholders, proceso de negocio, roles
     Scrum, división de tareas, Definición de Terminado e iteraciones con QA.
   - Faltaban métricas → 22 KPI con fórmula, meta y fuente, ya medidos en un panel.
   - Ciclo «¿te parece?» → integrado en el proceso y en el plan (Iteración 3C).

3. Problema (con datos). En 2024 el Perú tuvo 2.3 millones de mipymes; el 94.4% son microempresas y más del 85%
   está en comercio y servicios (Produce). La informalidad llegó al 86.5% de las mypes en 2025 (ComexPerú) y cerca
   de 7 de cada 10 trabajadores son informales (INEI). Conclusión: millones de microemprendedores deben decidir
   precio, producto, canal y promoción sin poder pagar un consultor ni saber marketing.

4. Público objetivo y stakeholders. Segmento del MVP: microemprendedores de repostería en Lima, a menudo informales.
   Usuarios tempranos: venden por Instagram o WhatsApp y tienen menos de 1 año. Rumbo no exige RUC.
   Stakeholders (tabla corta): emprendedor (usuario principal), aliado o proveedor (cliente que paga),
   administrador, profesor (sponsor académico), grupo de contenido (usa el megaprompt), Google Cloud (proveedor de IA).

5. Propuesta de valor (Respuesta a la observación 1). Frase central: «Rumbo le dice al microemprendedor dónde está
   parado frente a su competencia cercana, qué cambiar primero y cuánto invertir este mes, en minutos y gratis».
   Lienzo de valor en 2 columnas:
   - Dolores: no sabe marketing; poco capital y miedo a «quemar» dinero; la asesoría es cara y lenta.
   - Aliviadores: diagnóstico automático (radar, posicionamiento, 4P); tope de inversión de 20% del capital;
     onboarding de 5 minutos.
   - Alegrías: plan de 4 semanas aprobado en el ciclo «¿te parece?»; cuánto invertir por canal; seguimiento
     contra la meta.

6. Valor agregado frente a las alternativas. Tabla con columnas «Hacerlo solo» | «Consultor o agencia» |
   «Chatbot de IA genérico» | «Rumbo». Filas y valores en ese orden:
   - Usa datos de la competencia cercana: No | Sí (manual) | No | Sí (automático).
   - Dice cuánto invertir según su capital: No | Sí | Sin datos del negocio | Sí (regla RN-03).
   - Costo para el emprendedor: S/ 0 | Alto | Bajo | S/ 0.
   - Seguimiento contra la meta: No | A veces | No | Sí.
   - Conecta con proveedores: No | A veces | No | Sí (marketplace).
   - Insumo reutilizable en otras IA: No | No | — | Sí (megaprompt).
   Resalta la columna Rumbo en terracota.

7. Modelo de negocio. Marketplace de dos lados. El emprendedor usa Rumbo GRATIS (RN-07). Los aliados pagan de dos
   formas:
   - comisión de 10% solo cuando cierran un trabajo (RN-01; Fiverr cobra 20% al vendedor);
   - anuncios patrocinados desde S/ 20 por semana, siempre etiquetados como «Patrocinado» y sin alterar el
     análisis (RN-02 y RN-05).
   Escenario ilustrativo mensual con 100 emprendedores activos: 15% pide cotización → 15 trabajos × S/ 150 × 10% =
   S/ 225; 10 aliados × 2 semanas × S/ 20 = S/ 400. Total S/ 625 al mes, frente a un costo de IA de ~USD 16 al mes
   (cubierto con créditos de GCP). Métrica clave del negocio: conversión al marketplace (A-06).
   Incluye un Lean Canvas pequeño o un diagrama simple de flujo de dinero.

8. Proceso de negocio principal: asesoría estratégica virtual automatizada (Respuesta a la observación 4).
   Diagrama de flujo horizontal:
   Captar (registro) → Diagnosticar (onboarding + escaneo de competencia) → Analizar (posicionamiento + 4P) →
   Planificar (plan + inversión + promociones) → rombo «¿Te parece este plan?»:
   - «Ajustar / Regenerar» vuelve a Planificar;
   - «Sí, aprobar» va a Ejecutar (aliados) y a Exportar megaprompt → Medir (ventas contra meta);
   - «Bajo la meta» vuelve a Planificar.

9. Cómo aplicamos ágil (Respuesta a la observación 4).
   - Backlog: 27 historias de usuario, 112 Story Points, 9 épicas, priorizadas con MoSCoW (17 Must, 7 Should,
     3 Could). Cada historia cumple INVEST y tiene 3 escenarios Gherkin.
   - Ejemplo de historia: «Como emprendedor, quiero ver un radar de competidores clasificados por nivel de
     amenaza». Su escenario: «Dado que mi análisis terminó, cuando abro el Radar, entonces veo los competidores
     de mi radio con su nivel de amenaza».
   - Roles Scrum: Product Owner Giancarlo Aguirre; Scrum Master rotativo.
   - Definición de Terminado: código revisado, pruebas en verde, telemetría, Gherkin verificado por el PO y
     documentación al día.
   - Ciclo por iteración: construir → QA automático → revisión visual del PO → VISTO BUENO → publicar en una rama
     de GitHub.

10. División de tareas. Tabla: integrante, responsabilidad, historias y SP.
    - Giancarlo Aguirre · backend y seguridad (autenticación, roles, telemetría, escaneo, aliados): 38 SP.
    - César Dionicio · frontend y UX (onboarding, radar, marketplace, seguimiento, estados): 36 SP.
    - Ernesto Salazar · IA, métricas y documentación (posicionamiento, 4P, plan, megaprompt): 38 SP.
    Regla: nadie aprueba su propia historia (QA cruzado).

11. Iteraciones: cumplidas y pendientes. Línea de tiempo con estado:
    - 0–1B · Diseño, backlog, arquitectura y contratos: cumplida.
    - 2 · Registro, login, roles, cierre de sesión y panel de métricas (17 SP): cumplida.
    - 3A · Onboarding en 4 pasos (13 SP): cumplida.
    - 3B · Escaneo de competencia, radar, posicionamiento y 4P (23 SP): cumplida.
    - 3C · Plan estratégico, «¿te parece?», inversión y promociones (21 SP): siguiente.
    - 4 · Megaprompt, ventas vs. meta, marketplace, anuncios y moderación (33 SP): pendiente.
    - 5 · Estados vacíos y de error, cuenta y piloto SUS (5 SP): pendiente.
    - 6 · Despliegue en la nube y Vertex AI real: pendiente.
    Barra de avance: 53 de 112 SP (47%), 13 de 27 historias aprobadas. Velocidad: 17, 13 y 23 SP por iteración.
    Usa la captura 99_hoja_de_ruta.png.

12. Demo: onboarding (pantallas 04 a 07). Mosaico de 4 capturas.
    - Perfil: nombre, distrito, antigüedad y canales.
    - Catálogo: costo y precio; el margen se calcula solo y avisa «Estás vendiendo a pérdida».
    - Capital y meta: el presupuesto no puede superar el capital.
    - Zona: mapa y radio de 0,5 a 10 km.
    Frase: «En 5 minutos el sistema ya tiene lo que necesita; el usuario no escribe un plan, lo recibe».

13. Demo: análisis automático (pantallas 08 y 10).
    - Progreso por etapas: competencia, reseñas, posicionamiento y 4P.
    - Radar: 14 competidores en 2 km (3 de amenaza alta, 8 media, 3 baja), con filtro.
    - Regla de amenaza explicable: 40% cercanía + 35% precio parecido + 25% calificación.

14. Demo: posicionamiento y 4P (pantallas 11 y 12) (Respuesta a la observación 2).
    - Matriz precio vs. calidad percibida: el negocio cae en el cuadrante Premium. Su precio promedio es S/ 46
      frente a S/ 43 de la zona (7% más).
    - Diagnóstico 4P con puntaje y evidencia: Producto 8/10, Precio 7/10, Plaza 7/10, Promoción 7/10. Ejemplo
      de evidencia: «S/ 46 frente a S/ 43 de 13 competidores con precio publicado».
    Mensaje: «Cada hallazgo cita el dato que lo prueba; no es una opinión de la IA».

15. Calidad y QA. Pirámide de pruebas:
    - unitarias: 39 en la Iteración 2, 35 en la 3A y 27 en la 3B;
    - integración con la base de datos real;
    - QA automático de punta a punta por iteración (Iteración 2: 15/15, 3A: 17/17, 3B: 17/17);
    - regresión completa en cada entrega;
    - revisión visual del PO.
    Seguridad probada: control de acceso por rol y anti-IDOR (un usuario no puede ver los datos de otro: responde
    404), contraseñas con Argon2id, sesión con JWT en cookie httpOnly, límite de 60 pedidos por minuto.
    Bugs encontrados y corregidos en QA: BUG-001 (permiso de la base de datos) y BUG-002 (codificación en Windows).
    Gráfico de barras con los resultados de QA.

16. Métricas: cómo medimos (Respuesta a la observación 4: «¿cómo mides?»). Muestra 6 KPI con meta y valor actual:
    - A-01 tasa de onboarding completo (meta ≥ 70%);
    - A-03 aprobación del plan (meta ≥ 60%, se mide desde la 3C);
    - A-06 conversión al marketplace (meta ≥ 15%, métrica clave del negocio);
    - A-09 latencia de la API: 218 ms medidos (meta < 800 ms);
    - A-10 latencia de la IA: 1,5 s medidos (meta < 60 s);
    - A-11 errores 5xx: 0% medido (meta < 1%).
    Nota: cada métrica tiene fórmula, fuente y sustento (por ejemplo, Nielsen para tiempos de respuesta y SUS ≥ 68
    para usabilidad). Validación con usuarios: piloto SUS de 5 a 10 emprendedores en la Iteración 5.

17. Arquitectura (resumen de una diapositiva). Arquitectura orientada a servicios, no monolítica:
    - web en Next.js;
    - API Gateway;
    - 5 servicios: identidad, negocio, inteligencia (IA), marketplace y telemetría;
    - eventos asíncronos sobre Redis Streams;
    - PostgreSQL con un esquema por servicio.
    IA: hoy un proveedor de demostración con 30 reposterías ficticias y la misma interfaz que Gemini (Vertex AI),
    que se conecta en cuanto se active el proyecto de Google Cloud. Diagrama simple de cajas.

18. Próximos pasos y cierre.
    - Iteración 3C: plan estratégico de 4 semanas con «¿Te parece este plan? Sí / Ajustar / Regenerar»,
      cuánto invertir y en qué canal (tope de 20% del capital) y promociones basadas en reseñas.
    - Iteración 4: megaprompt de 8 secciones, ventas vs. meta y marketplace.
    - Iteración 5: piloto con usuarios.
    Cierre: «Rumbo: menos adivinar, más vender». Agradecimiento y preguntas.

NOTAS DEL ORADOR
En cada diapositiva escribe 60 a 90 palabras de guion en primera persona plural, con lenguaje simple.
Asigna orador:
- diapositivas 1–7: Giancarlo;
- diapositivas 8–11 y 15–16: Ernesto;
- diapositivas 12–14 y 17: César;
- diapositiva 18: Giancarlo.
En la diapositiva 12 agrega la indicación «Cambiar al navegador: demo en vivo con el prototipo» y en la 15
«Volver a la presentación».

REGLAS
- No inventes cifras: usa solo los datos de este prompt.
- Las cifras de ingresos son un «escenario ilustrativo con supuestos a validar», no una proyección. Dilo así.
- Indica que los competidores de la demo son datos de demostración.
- Las fuentes de los datos del problema (Produce, ComexPerú, INEI) van en letra pequeña al pie de la diapositiva 3.
- Entrega el archivo .pptx descargable.
```

---

## Guion corto para la demo en vivo (2 minutos)
1. **03 Login → 09 Inicio** (flecha →): «Así ve su negocio Ana, una repostera de Los Olivos».
2. **04 a 07**: «Los 4 pasos del onboarding: 5 minutos y sin saber marketing».
3. **08 Progreso**: «El sistema busca a su competencia y la analiza solo».
4. **10 Radar**: pulsa «Amenaza alta». «Estos 3 compiten directo con ella».
5. **11 Posicionamiento**: «Está en Premium: cobra 7% más que la zona y debe justificarlo».
6. **12 Análisis 4P**: «Cada recomendación trae su evidencia».
7. **Hoja de ruta**: «Lo que sigue: el plan estratégico con el “¿te parece?”».
