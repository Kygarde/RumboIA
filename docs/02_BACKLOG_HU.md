# 02 · Backlog de Historias de Usuario y RNF

Proyecto **Rumbo** · Iteración 1A · Actualizado: 04/12/2026 · Estado: **pendiente de VISTO BUENO**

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
  D --> E{¿Te parece este plan?}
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
| EP-01 | Acceso y cuentas | HU-001, HU-002, HU-003, HU-004 |
| EP-02 | Onboarding del negocio | HU-005, HU-006, HU-007, HU-008 |
| EP-03 | Diagnóstico competitivo | HU-009, HU-010, HU-011, HU-012 |
| EP-04 | Plan estratégico automatizado | HU-013, HU-014, HU-015, HU-016 |
| EP-05 | Exportación a otras IA | HU-017, HU-018 |
| EP-06 | Seguimiento de resultados | HU-019 |
| EP-07 | Marketplace y monetización | HU-020, HU-021, HU-022, HU-023 |
| EP-08 | Administración y telemetría | HU-024, HU-025 |
| EP-09 | Experiencia transversal | HU-026, HU-027 |

## 4. Resumen del backlog
**Total:** 27 HU · 112 Story Points. **Must:** 17 HU / 75 SP · **Should:** 7 HU / 27 SP · **Could:** 3 HU / 10 SP

| ID | Épica | Narrativa (resumen) | MoSCoW | SP | Iter. | Responsable | Estado |
|---|---|---|---|---|---|---|---|
| HU-001 | EP-01 | Como visitante, quiero registrarme eligiendo si soy emprendedor o aliado | Must | 3 | 2 | Giancarlo Aguirre | Aprobada |
| HU-002 | EP-01 | Como usuario registrado, quiero iniciar sesión con correo y contraseña | Must | 3 | 2 | Giancarlo Aguirre | Aprobada |
| HU-003 | EP-01 | Como usuario, quiero que el sistema restrinja cada pantalla y endpoint según mi rol | Must | 5 | 2 | Giancarlo Aguirre | Aprobada |
| HU-004 | EP-01 | Como usuario, quiero cerrar sesión | Should | 1 | 2 | Giancarlo Aguirre | Aprobada |
| HU-005 | EP-02 | Como emprendedor, quiero registrar el perfil de mi negocio (nombre, rubro, distrito, antigüedad y canales de venta) | Must | 3 | 3A | César Dionicio | Aprobada |
| HU-006 | EP-02 | Como emprendedor, quiero cargar mi catálogo con costo, precio y foto de cada producto | Must | 5 | 3A | César Dionicio | Aprobada |
| HU-007 | EP-02 | Como emprendedor, quiero declarar mi capital disponible, mi presupuesto mensual de marketing y mi objetivo | Must | 2 | 3A | César Dionicio | Aprobada |
| HU-008 | EP-02 | Como emprendedor, quiero definir en un mapa mi zona y el radio de búsqueda de competencia | Must | 3 | 3A | César Dionicio | Aprobada |
| HU-009 | EP-03 | Como emprendedor, quiero que el sistema escanee la competencia cercana y me muestre el progreso por etapas | Must | 8 | 3B | Giancarlo Aguirre | Aprobada |
| HU-010 | EP-03 | Como emprendedor, quiero ver un radar de competidores clasificados por nivel de amenaza | Must | 5 | 3B | César Dionicio | Aprobada |
| HU-011 | EP-03 | Como emprendedor, quiero ver mi posición en una matriz de precio contra calidad percibida | Must | 5 | 3B | Ernesto Salazar | Aprobada |
| HU-012 | EP-03 | Como emprendedor, quiero recibir un diagnóstico de Producto, Precio, Plaza y Promoción con puntaje y hallazgos | Must | 5 | 3B | Ernesto Salazar | Aprobada |
| HU-013 | EP-04 | Como emprendedor, quiero obtener un plan estratégico con objetivo, estrategias por P y cronograma de 4 semanas | Must | 8 | 3C | Ernesto Salazar | Aprobada |
| HU-014 | EP-04 | Como emprendedor, quiero aprobar, ajustar o regenerar el plan respondiendo «¿Te parece este plan?» | Must | 5 | 3C | Ernesto Salazar | Aprobada |
| HU-015 | EP-04 | Como emprendedor, quiero ver cuánto invertir este mes, cómo repartirlo por canal y el retorno estimado | Must | 3 | 3C | Ernesto Salazar | Aprobada |
| HU-016 | EP-04 | Como emprendedor, quiero recibir promociones concretas basadas en la competencia y en reseñas públicas | Should | 5 | 3C | Ernesto Salazar | Aprobada |
| HU-017 | EP-05 | Como emprendedor, quiero exportar mi plan aprobado como un megaprompt estructurado en 8 secciones | Must | 5 | 4A | Ernesto Salazar | Aprobada |
| HU-018 | EP-05 | Como emprendedor, quiero ver mis exportaciones anteriores | Could | 2 | 4A | Ernesto Salazar | Aprobada |
| HU-019 | EP-06 | Como emprendedor, quiero registrar mis ventas y compararlas con la meta del plan | Should | 5 | 4A | César Dionicio | Aprobada |
| HU-020 | EP-07 | Como emprendedor, quiero buscar aliados por categoría y pedirles una cotización | Should | 5 | 4B | César Dionicio | Pendiente |
| HU-021 | EP-07 | Como aliado, quiero gestionar mis solicitudes y marcar trabajos cerrados con su monto | Should | 5 | 4B | Giancarlo Aguirre | Pendiente |
| HU-022 | EP-07 | Como aliado, quiero crear un anuncio patrocinado con público, duración y presupuesto | Could | 5 | 4B | Giancarlo Aguirre | Pendiente |
| HU-023 | EP-07 | Como emprendedor, quiero ver anuncios patrocinados relevantes, claramente etiquetados | Could | 3 | 4B | César Dionicio | Pendiente |
| HU-024 | EP-08 | Como administrador, quiero aprobar o rechazar anuncios y activar o desactivar usuarios | Should | 3 | 4B | Giancarlo Aguirre | Pendiente |
| HU-025 | EP-08 | Como administrador, quiero ver un panel de métricas de producto y técnicas con datos reales | Must | 5 | 2 | Giancarlo Aguirre | Aprobada |
| HU-026 | EP-09 | Como usuario, quiero ver estados vacíos y de error claros, con una salida en cada caso | Must | 2 | 5 | César Dionicio | Pendiente |
| HU-027 | EP-09 | Como usuario, quiero editar los datos de mi cuenta y de mi negocio y poder eliminar mi cuenta | Should | 3 | 5 | César Dionicio | Pendiente |

### Fuera del alcance del MVP
| Funcionalidad | Prioridad | Motivo |
|---|---|---|
| Generación automática de reels y contenido para redes | Won't (MVP) | Lo cubre otro equipo (indicación del profesor). Rumbo entrega el megaprompt como insumo. |
| Rubros distintos a repostería | Won't (MVP) | Ampliación futura. El MVP se valida con un solo rubro. |
| Recuperación de contraseña por correo | Won't (MVP) | Requiere un servicio de correo y una pantalla nueva. Pasa a una fase posterior si se aprueba. |
| Pasarela de pago real para anuncios y comisiones | Won't (MVP) | En el MVP, el pago se simula y los montos se registran en BD. |

## 5. Plan de iteraciones (carga en Story Points)
| Iteración | HU | SP |
|---|---|---|
| 2 | HU-001, HU-002, HU-003, HU-004, HU-025 | 17 |
| 3A | HU-005, HU-006, HU-007, HU-008 | 13 |
| 3B | HU-009, HU-010, HU-011, HU-012 | 23 |
| 3C | HU-013, HU-014, HU-015, HU-016 | 21 |
| 4A | HU-017, HU-018, HU-019 | 12 |
| 4B | HU-020, HU-021, HU-022, HU-023, HU-024 | 21 |
| 5 | HU-026, HU-027 | 5 |

## 6. División de tareas del equipo (propuesta)
| Integrante | HU asignadas | SP |
|---|---|---|
| César Dionicio | HU-005, HU-006, HU-007, HU-008, HU-010, HU-019, HU-020, HU-023, HU-026, HU-027 | 36 |
| Ernesto Salazar | HU-011, HU-012, HU-013, HU-014, HU-015, HU-016, HU-017, HU-018 | 38 |
| Giancarlo Aguirre | HU-001, HU-002, HU-003, HU-004, HU-009, HU-021, HU-022, HU-024, HU-025 | 38 |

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

### EP-01 · Acceso y cuentas
#### EP-01 / HU-001
**Narrativa:** Como **visitante**, quiero **registrarme eligiendo si soy emprendedor o aliado**, para **acceder a las funciones que corresponden a mi tipo de cuenta**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 3 | 2 | Giancarlo Aguirre | `02_registro` | A-01, A-15 | Aprobada |

```gherkin
Característica: Registrarme eligiendo si soy emprendedor o aliado
  Escenario 1: Registro exitoso
    Dado que estoy en la pantalla de registro
    Cuando elijo «Soy emprendedor», completo nombre, correo y una contraseña válida y acepto los términos
    Entonces se crea mi cuenta con rol emprendedor y entro al paso 1 del onboarding
  Escenario 2: Correo duplicado
    Dado que ya existe una cuenta con mi correo
    Cuando envío el formulario
    Entonces veo «Este correo ya está registrado» y no se crea otra cuenta
  Escenario 3: Contraseña débil
    Dado que escribo una contraseña de menos de 8 caracteres o sin números
    Cuando intento crear la cuenta
    Entonces el botón queda deshabilitado y veo la regla de contraseña que falta
```
#### EP-01 / HU-002
**Narrativa:** Como **usuario registrado**, quiero **iniciar sesión con correo y contraseña**, para **entrar a mi panel de forma segura**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 3 | 2 | Giancarlo Aguirre | `03_login` | A-09, A-11 | Aprobada |

```gherkin
Característica: Iniciar sesión con correo y contraseña
  Escenario 1: Login correcto
    Dado que tengo una cuenta activa
    Cuando ingreso correo y contraseña correctos
    Entonces entro a mi panel según mi rol (emprendedor, aliado o admin)
  Escenario 2: Credenciales inválidas
    Dado que escribo una contraseña incorrecta
    Cuando pulso «Ingresar»
    Entonces veo «Correo o contraseña incorrectos» sin revelar cuál de los dos falló
  Escenario 3: Bloqueo por intentos
    Dado que fallé 5 veces seguidas en 15 minutos
    Cuando intento otra vez
    Entonces el sistema bloquea el acceso 15 minutos y registra el evento de seguridad
```
#### EP-01 / HU-003
**Narrativa:** Como **usuario**, quiero **que el sistema restrinja cada pantalla y endpoint según mi rol**, para **que nadie vea ni modifique datos que no le corresponden**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 2 | Giancarlo Aguirre | `09_dashboard_emprendedor`, `20_panel_aliado`, `22_panel_admin` | A-11 | Aprobada |

```gherkin
Característica: Que el sistema restrinja cada pantalla y endpoint según mi rol
  Escenario 1: Acceso permitido
    Dado que soy emprendedor autenticado
    Cuando abro mi plan estratégico
    Entonces veo solo los datos de mi negocio
  Escenario 2: Acceso a recurso ajeno (IDOR)
    Dado que soy emprendedor autenticado
    Cuando pido por URL o API el plan de otro negocio
    Entonces recibo 404 y se registra el intento
  Escenario 3: Rol insuficiente
    Dado que soy aliado
    Cuando intento abrir el panel de administración
    Entonces recibo 403 y se me redirige a mi panel
```
#### EP-01 / HU-004
**Narrativa:** Como **usuario**, quiero **cerrar sesión**, para **proteger mi cuenta en equipos compartidos**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Should | 1 | 2 | Giancarlo Aguirre | `09_dashboard_emprendedor`, `03_login` | — | Aprobada |

```gherkin
Característica: Cerrar sesión
  Escenario 1: Cierre exitoso
    Dado que tengo sesión activa
    Cuando pulso «Cerrar sesión» en el menú del avatar
    Entonces mi sesión se invalida y vuelvo a 03_login
  Escenario 2: Token revocado
    Dado que cerré sesión
    Cuando reutilizo la cookie anterior en otra pestaña
    Entonces el servidor responde 401
  Escenario 3: Sesión expirada
    Dado que pasaron más de 24 h sin actividad
    Cuando intento navegar
    Entonces se me pide iniciar sesión de nuevo con el mensaje «Tu sesión expiró»
```

### EP-02 · Onboarding del negocio
#### EP-02 / HU-005
**Narrativa:** Como **emprendedor**, quiero **registrar el perfil de mi negocio (nombre, rubro, distrito, antigüedad y canales de venta)**, para **que el análisis parta de mi realidad**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 3 | 3A | César Dionicio | `04_onboarding_perfil_negocio`, `24_estado_vacio_sin_plan` | A-01, A-02 | Aprobada |

```gherkin
Característica: Registrar el perfil de mi negocio (nombre, rubro, distrito, antigüedad y canales de venta)
  Escenario 1: Perfil completo
    Dado que estoy en el paso 1 del onboarding
    Cuando lleno todos los campos y pulso «Continuar»
    Entonces se guarda el perfil y avanzo al paso 2
  Escenario 2: Campos obligatorios
    Dado que dejo vacío el nombre o el distrito
    Cuando pulso «Continuar»
    Entonces veo el campo marcado en rojo con «Este dato es obligatorio» y no avanzo
  Escenario 3: Retomar onboarding
    Dado que cerré el navegador en el paso 1
    Cuando vuelvo a iniciar sesión
    Entonces regreso al paso 1 con los datos que ya había guardado
```
#### EP-02 / HU-006
**Narrativa:** Como **emprendedor**, quiero **cargar mi catálogo con costo, precio y foto de cada producto**, para **conocer mi margen y que se analice mi producto y precio**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 3A | César Dionicio | `05_onboarding_catalogo` | A-01 | Aprobada |

```gherkin
Característica: Cargar mi catálogo con costo, precio y foto de cada producto
  Escenario 1: Agregar productos
    Dado que estoy en el paso 2
    Cuando agrego un producto con costo S/ 38 y precio S/ 65
    Entonces veo el margen calculado de 42% en verde
  Escenario 2: Precio menor al costo
    Dado que el precio es menor que el costo
    Cuando guardo el producto
    Entonces veo el margen en rojo y la advertencia «Estás vendiendo a pérdida»
  Escenario 3: Catálogo vacío
    Dado que no agregué ningún producto
    Cuando pulso «Continuar»
    Entonces veo «Agrega al menos 1 producto» y no avanzo
```
#### EP-02 / HU-007
**Narrativa:** Como **emprendedor**, quiero **declarar mi capital disponible, mi presupuesto mensual de marketing y mi objetivo**, para **recibir recomendaciones de inversión realistas para mi bolsillo**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 2 | 3A | César Dionicio | `06_onboarding_capital_metas` | A-01 | Aprobada |

```gherkin
Característica: Declarar mi capital disponible, mi presupuesto mensual de marketing y mi objetivo
  Escenario 1: Datos válidos
    Dado que estoy en el paso 3
    Cuando indico capital S/ 1,500, presupuesto S/ 300 y objetivo «Mis primeras ventas»
    Entonces se guardan y avanzo al paso 4
  Escenario 2: Presupuesto mayor al capital
    Dado que el presupuesto supera el capital
    Cuando pulso «Continuar»
    Entonces veo «El presupuesto no puede superar tu capital» y no avanzo
  Escenario 3: Montos inválidos
    Dado que escribo un monto negativo o con letras
    Cuando salgo del campo
    Entonces el campo se marca en rojo con «Ingresa un monto válido en soles»
```
#### EP-02 / HU-008
**Narrativa:** Como **emprendedor**, quiero **definir en un mapa mi zona y el radio de búsqueda de competencia**, para **que el análisis compare mi negocio solo con competidores cercanos**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 3 | 3A | César Dionicio | `07_onboarding_competencia_zona` | A-01, A-02 | Aprobada |

```gherkin
Característica: Definir en un mapa mi zona y el radio de búsqueda de competencia
  Escenario 1: Zona definida
    Dado que estoy en el paso 4
    Cuando ubico mi pin, elijo radio de 2 km y pulso «Generar mi plan»
    Entonces se guarda la zona y empieza el análisis
  Escenario 2: Radio fuera de rango
    Dado que intento un radio menor a 0.5 km o mayor a 10 km
    Cuando muevo el control
    Entonces el control se limita al rango permitido
  Escenario 3: Mapa no disponible
    Dado que el servicio de mapas no responde
    Cuando abro el paso 4
    Entonces puedo escribir mi distrito como alternativa y el análisis usa su centro
```

### EP-03 · Diagnóstico competitivo
#### EP-03 / HU-009
**Narrativa:** Como **emprendedor**, quiero **que el sistema escanee la competencia cercana y me muestre el progreso por etapas**, para **saber que el análisis avanza y cuánto falta**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 8 | 3B | Giancarlo Aguirre | `08_analisis_en_progreso`, `25_estado_error` | A-02, A-10, A-12 | Aprobada |

```gherkin
Característica: Que el sistema escanee la competencia cercana y me muestre el progreso por etapas
  Escenario 1: Escaneo exitoso
    Dado que terminé el onboarding
    Cuando se inicia el análisis
    Entonces veo las etapas con checks y al final se guardan los competidores encontrados
  Escenario 2: Sin competidores
    Dado que no hay negocios del rubro en el radio
    Cuando termina el escaneo
    Entonces veo «No encontramos competidores en 2 km» y la opción de ampliar el radio
  Escenario 3: Fallo de servicio externo
    Dado que la fuente de datos falla
    Cuando corre el escaneo
    Entonces veo 25_estado_error con «Reintentar» y mis datos del onboarding siguen guardados
```
#### EP-03 / HU-010
**Narrativa:** Como **emprendedor**, quiero **ver un radar de competidores clasificados por nivel de amenaza**, para **saber contra quién compito directamente**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 3B | César Dionicio | `10_radar_competencia`, `24_estado_vacio_sin_plan` | — | Aprobada |

```gherkin
Característica: Ver un radar de competidores clasificados por nivel de amenaza
  Escenario 1: Radar con datos
    Dado que el escaneo encontró 14 competidores
    Cuando abro «Radar»
    Entonces veo el mapa con pines rojo, ámbar y verde y la lista con distancia, precio promedio y calificación
  Escenario 2: Filtro por amenaza
    Dado que estoy en el radar
    Cuando elijo «Amenaza alta»
    Entonces solo veo los competidores de amenaza alta en el mapa y la lista
  Escenario 3: Sin análisis previo
    Dado que aún no tengo análisis
    Cuando abro «Radar»
    Entonces veo 24_estado_vacio_sin_plan con el botón «Empezar ahora»
```
#### EP-03 / HU-011
**Narrativa:** Como **emprendedor**, quiero **ver mi posición en una matriz de precio contra calidad percibida**, para **entender si soy gama alta, media o baja frente a mi zona**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 3B | Ernesto Salazar | `11_mapa_posicionamiento` | — | Aprobada |

```gherkin
Característica: Ver mi posición en una matriz de precio contra calidad percibida
  Escenario 1: Mapa de posicionamiento
    Dado que existe un análisis
    Cuando abro «Posicionamiento»
    Entonces veo la matriz con los competidores en gris, mi punto «Tú» en terracota y el cuadrante en el que estoy
  Escenario 2: Lectura de la IA
    Dado que veo la matriz
    Cuando reviso la tarjeta «Lectura de tu posición»
    Entonces leo una explicación de 2 o 3 frases basada en mis precios y en los de la zona
  Escenario 3: Datos insuficientes
    Dado que hay menos de 3 competidores con precio
    Cuando abro la vista
    Entonces veo un aviso de que el posicionamiento es referencial y por qué
```
#### EP-03 / HU-012
**Narrativa:** Como **emprendedor**, quiero **recibir un diagnóstico de Producto, Precio, Plaza y Promoción con puntaje y hallazgos**, para **saber qué parte de mi negocio mejorar primero**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 3B | Ernesto Salazar | `12_analisis_4p`, `25_estado_error` | A-10, A-12 | Aprobada |

```gherkin
Característica: Recibir un diagnóstico de Producto, Precio, Plaza y Promoción con puntaje y hallazgos
  Escenario 1: Diagnóstico 4P
    Dado que existe un análisis
    Cuando abro «Análisis 4P»
    Entonces veo 4 tarjetas con puntaje sobre 10 y al menos 1 hallazgo por P
  Escenario 2: Hallazgos con evidencia
    Dado que veo un hallazgo de precio
    Cuando lo leo
    Entonces el hallazgo cita el dato comparado (por ejemplo, «20% por debajo del promedio»)
  Escenario 3: Respuesta inválida de la IA
    Dado que la IA devuelve un formato inválido
    Cuando se genera el diagnóstico
    Entonces el sistema reintenta 1 vez y, si vuelve a fallar, muestra 25_estado_error y registra el fallo
```

### EP-04 · Plan estratégico automatizado
#### EP-04 / HU-013
**Narrativa:** Como **emprendedor**, quiero **obtener un plan estratégico con objetivo, estrategias por P y cronograma de 4 semanas**, para **saber qué hacer cada semana sin saber de marketing**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 8 | 3C | Ernesto Salazar | `13_plan_estrategico` | A-02, A-10 | Aprobada |

```gherkin
Característica: Obtener un plan estratégico con objetivo, estrategias por P y cronograma de 4 semanas
  Escenario 1: Plan generado
    Dado que tengo diagnóstico 4P
    Cuando abro «Plan estratégico»
    Entonces veo el objetivo, 3 estrategias con su P, el cronograma y el estado «Borrador»
  Escenario 2: Coherencia con el capital
    Dado que mi presupuesto es S/ 300
    Cuando se genera el plan
    Entonces ninguna acción del plan supera el presupuesto declarado
  Escenario 3: Timeout de la IA
    Dado que la IA tarda más de 60 s
    Cuando se genera el plan
    Entonces veo el mensaje de demora con la opción de recibir un aviso y el proceso sigue en segundo plano
```
#### EP-04 / HU-014
**Narrativa:** Como **emprendedor**, quiero **aprobar, ajustar o regenerar el plan respondiendo «¿Te parece este plan?»**, para **que el plan se adapte a lo que realmente puedo hacer**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 3C | Ernesto Salazar | `13_plan_estrategico`, `14_ajuste_plan` | A-03, A-04 | Aprobada |

```gherkin
Característica: Aprobar, ajustar o regenerar el plan respondiendo «¿Te parece este plan?»
  Escenario 1: Aprobar
    Dado que veo un plan en borrador
    Cuando pulso «Sí, aprobar plan»
    Entonces el estado cambia a «Aprobado» y se habilita «Exportar megaprompt»
  Escenario 2: Ajustar
    Dado que abro «Ajustar» y escribo «Prefiero ferias, no delivery»
    Cuando pulso «Aplicar cambios»
    Entonces se genera una nueva versión que reemplaza delivery por ferias y se guarda la versión anterior
  Escenario 3: Límite de regeneraciones
    Dado que ya regeneré 5 veces hoy
    Cuando pulso «Regenerar»
    Entonces veo «Llegaste al límite diario de regeneraciones» y el botón se deshabilita
```
#### EP-04 / HU-015
**Narrativa:** Como **emprendedor**, quiero **ver cuánto invertir este mes, cómo repartirlo por canal y el retorno estimado**, para **invertir con criterio según mi capital**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 3 | 3C | Ernesto Salazar | `15_recomendacion_inversion` | — | Aprobada |

```gherkin
Característica: Ver cuánto invertir este mes, cómo repartirlo por canal y el retorno estimado
  Escenario 1: Recomendación
    Dado que tengo un plan
    Cuando abro «Inversión»
    Entonces veo el monto total, el % de mi capital, la distribución por canal y un rango de retorno
  Escenario 2: Tope por capital
    Dado que mi capital es S/ 500
    Cuando se calcula la recomendación
    Entonces el monto sugerido no supera el porcentaje máximo de capital definido por regla de negocio
  Escenario 3: Aviso de estimación
    Dado que veo el retorno estimado
    Cuando reviso la tarjeta
    Entonces veo el aviso «Estimación referencial. Ajusta según tus resultados reales»
```
#### EP-04 / HU-016
**Narrativa:** Como **emprendedor**, quiero **recibir promociones concretas basadas en la competencia y en reseñas públicas**, para **atraer clientes que mi competencia no está atendiendo**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Should | 5 | 3C | Ernesto Salazar | `16_promociones_sugeridas` | — | Aprobada |

```gherkin
Característica: Recibir promociones concretas basadas en la competencia y en reseñas públicas
  Escenario 1: Promociones sugeridas
    Dado que existe un análisis
    Cuando abro «Promociones»
    Entonces veo al menos 3 promociones con su porqué y costo estimado
  Escenario 2: Agregar al plan
    Dado que veo una promoción
    Cuando pulso «Agregar al plan»
    Entonces la promoción aparece como acción en el cronograma
  Escenario 3: Sin reseñas disponibles
    Dado que no hay reseñas en la zona
    Cuando se generan las promociones
    Entonces se basan solo en precios y catálogo y se indica que no hubo reseñas
```

### EP-05 · Exportación a otras IA
#### EP-05 / HU-017
**Narrativa:** Como **emprendedor**, quiero **exportar mi plan aprobado como un megaprompt estructurado en 8 secciones**, para **usarlo como insumo en otra IA para crear contenido o un plan de acción**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 4A | Ernesto Salazar | `13_plan_estrategico`, `26_exportar_plan_megaprompt` | A-05 | Aprobada |

```gherkin
Característica: Exportar mi plan aprobado como un megaprompt estructurado en 8 secciones
  Escenario 1: Exportar y copiar
    Dado que mi plan está aprobado
    Cuando elijo IA «Genérico», marco las 5 secciones, elijo una tarea y pulso «Generar megaprompt»
    Entonces veo la vista previa con las 8 secciones y puedo copiarla al portapapeles o descargarla como .md
  Escenario 2: Sin datos personales
    Dado que se genera el megaprompt
    Cuando reviso el texto
    Entonces no aparecen el nombre del titular, el correo, el teléfono ni la dirección exacta
  Escenario 3: Plan no aprobado
    Dado que mi plan sigue en borrador
    Cuando intento abrir la exportación
    Entonces el botón está deshabilitado con el aviso «Aprueba tu plan para exportarlo»
```
#### EP-05 / HU-018
**Narrativa:** Como **emprendedor**, quiero **ver mis exportaciones anteriores**, para **reutilizar un megaprompt sin generarlo de nuevo**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Could | 2 | 4A | Ernesto Salazar | `26_exportar_plan_megaprompt` | A-05 | Aprobada |

```gherkin
Característica: Ver mis exportaciones anteriores
  Escenario 1: Historial
    Dado que exporté 3 veces
    Cuando pulso «Ver exportaciones anteriores»
    Entonces veo la fecha, la IA de destino y la tarea de cada exportación
  Escenario 2: Reutilizar
    Dado que veo una exportación
    Cuando pulso «Copiar»
    Entonces se copia el texto guardado
  Escenario 3: Sin historial
    Dado que nunca exporté
    Cuando abro el historial
    Entonces veo «Aún no exportaste ningún plan»
```

### EP-06 · Seguimiento de resultados
#### EP-06 / HU-019
**Narrativa:** Como **emprendedor**, quiero **registrar mis ventas y compararlas con la meta del plan**, para **saber si el plan está funcionando y cuándo reajustarlo**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Should | 5 | 4A | César Dionicio | `19_seguimiento_metricas` | A-16 | Aprobada |

```gherkin
Característica: Registrar mis ventas y compararlas con la meta del plan
  Escenario 1: Registrar venta
    Dado que tengo un plan aprobado
    Cuando registro una venta de S/ 65
    Entonces se actualizan los KPI de pedidos y ventas y el gráfico de real contra meta
  Escenario 2: Sugerencia de reajuste
    Dado que voy por debajo del 70% de la meta en la semana 3
    Cuando abro «Métricas»
    Entonces veo una sugerencia de refuerzo con un botón para ajustar el plan
  Escenario 3: Monto inválido
    Dado que ingreso S/ 0 o un valor negativo
    Cuando pulso «Guardar»
    Entonces veo «Ingresa un monto mayor a 0»
```

### EP-07 · Marketplace y monetización
#### EP-07 / HU-020
**Narrativa:** Como **emprendedor**, quiero **buscar aliados por categoría y pedirles una cotización**, para **conseguir servicios (fotos, empaques, delivery) para ejecutar mi plan**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Should | 5 | 4B | César Dionicio | `17_marketplace_aliados`, `18_solicitud_cotizacion` | A-06 | Pendiente |

```gherkin
Característica: Buscar aliados por categoría y pedirles una cotización
  Escenario 1: Solicitar cotización
    Dado que estoy en «Aliados»
    Cuando elijo «Estudio Lumen» y envío la solicitud con detalle, fecha y presupuesto
    Entonces el aliado la recibe como «Pendiente» y yo veo la confirmación
  Escenario 2: Validación
    Dado que dejo vacío «¿Qué necesitas?»
    Cuando pulso «Enviar solicitud»
    Entonces veo «Describe lo que necesitas» y no se envía
  Escenario 3: Aliado inactivo
    Dado que el aliado fue desactivado
    Cuando intento solicitarle
    Entonces veo «Este aliado no está disponible» y sugerencias de la misma categoría
```
#### EP-07 / HU-021
**Narrativa:** Como **aliado**, quiero **gestionar mis solicitudes y marcar trabajos cerrados con su monto**, para **atender clientes nuevos y que la plataforma calcule su comisión**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Should | 5 | 4B | Giancarlo Aguirre | `20_panel_aliado` | A-07 | Pendiente |

```gherkin
Característica: Gestionar mis solicitudes y marcar trabajos cerrados con su monto
  Escenario 1: Cerrar trabajo
    Dado que tengo una solicitud aceptada
    Cuando la marco como «Cerrado» con monto S/ 150
    Entonces se registra el trabajo y se calcula la comisión según el porcentaje vigente
  Escenario 2: Responder solicitud
    Dado que tengo una solicitud «Pendiente»
    Cuando pulso «Responder» y envío precio y fecha
    Entonces el emprendedor ve la respuesta en su panel
  Escenario 3: Solicitud ajena
    Dado que soy aliado
    Cuando intento abrir una solicitud dirigida a otro aliado
    Entonces recibo 404
```
#### EP-07 / HU-022
**Narrativa:** Como **aliado**, quiero **crear un anuncio patrocinado con público, duración y presupuesto**, para **aparecer ante emprendedores que necesitan mi servicio**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Could | 5 | 4B | Giancarlo Aguirre | `21_crear_anuncio` | A-08 | Pendiente |

```gherkin
Característica: Crear un anuncio patrocinado con público, duración y presupuesto
  Escenario 1: Crear anuncio
    Dado que estoy en «Anuncios»
    Cuando completo título, público, 7 días y S/ 50 y pulso «Pagar y publicar»
    Entonces el anuncio queda «En revisión» hasta que el admin lo apruebe
  Escenario 2: Vista previa
    Dado que escribo el título
    Cuando miro la columna derecha
    Entonces veo la tarjeta tal como se mostrará con la etiqueta «Patrocinado»
  Escenario 3: Presupuesto bajo el mínimo
    Dado que pongo un presupuesto menor al mínimo vigente
    Cuando intento publicar
    Entonces veo el mínimo permitido y no se crea el anuncio
```
#### EP-07 / HU-023
**Narrativa:** Como **emprendedor**, quiero **ver anuncios patrocinados relevantes, claramente etiquetados**, para **descubrir servicios útiles sin confundirlos con recomendaciones del análisis**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Could | 3 | 4B | César Dionicio | `09_dashboard_emprendedor`, `17_marketplace_aliados` | A-08 | Pendiente |

```gherkin
Característica: Ver anuncios patrocinados relevantes, claramente etiquetados
  Escenario 1: Anuncio visible
    Dado que hay un anuncio aprobado para mi rubro y zona
    Cuando abro el dashboard o «Aliados»
    Entonces veo la tarjeta con la etiqueta «Patrocinado»
  Escenario 2: Registro de interacción
    Dado que veo un anuncio
    Cuando hago clic en «Ver aliado»
    Entonces se registran la impresión y el clic para el CTR
  Escenario 3: Sin anuncios
    Dado que no hay anuncios activos
    Cuando abro el dashboard
    Entonces el espacio no se muestra y no queda un hueco vacío
```

### EP-08 · Administración y telemetría
#### EP-08 / HU-024
**Narrativa:** Como **administrador**, quiero **aprobar o rechazar anuncios y activar o desactivar usuarios**, para **mantener la calidad y la seguridad de la plataforma**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Should | 3 | 4B | Giancarlo Aguirre | `22_panel_admin` | — | Pendiente |

```gherkin
Característica: Aprobar o rechazar anuncios y activar o desactivar usuarios
  Escenario 1: Aprobar anuncio
    Dado que hay un anuncio «En revisión»
    Cuando pulso «Aprobar»
    Entonces el anuncio pasa a «Activo» y el aliado recibe una notificación
  Escenario 2: Rechazar con motivo
    Dado que pulso «Rechazar»
    Cuando no escribo motivo
    Entonces se me exige un motivo antes de confirmar
  Escenario 3: Acceso no admin
    Dado que soy emprendedor
    Cuando llamo al endpoint de aprobación
    Entonces recibo 403
```
#### EP-08 / HU-025
**Narrativa:** Como **administrador**, quiero **ver un panel de métricas de producto y técnicas con datos reales**, para **demostrar el funcionamiento del sistema y tomar decisiones**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 5 | 2 | Giancarlo Aguirre | `22_panel_admin` | A-01, A-02, A-03, A-05, A-09, A-11 | Aprobada |

```gherkin
Característica: Ver un panel de métricas de producto y técnicas con datos reales
  Escenario 1: Panel con datos
    Dado que hay eventos registrados
    Cuando abro el panel admin
    Entonces veo el embudo, los KPI y la salud técnica calculados desde la tabla de eventos
  Escenario 2: Exportar métricas
    Dado que estoy en el panel
    Cuando pulso «Exportar CSV»
    Entonces descargo los KPI del período elegido
  Escenario 3: Sin eventos
    Dado que el sistema es nuevo
    Cuando abro el panel
    Entonces los KPI muestran 0 y el texto «Sin datos aún», sin errores
```

### EP-09 · Experiencia transversal
#### EP-09 / HU-026
**Narrativa:** Como **usuario**, quiero **ver estados vacíos y de error claros, con una salida en cada caso**, para **no quedarme bloqueado cuando falta información o algo falla**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Must | 2 | 5 | César Dionicio | `24_estado_vacio_sin_plan`, `25_estado_error` | A-11 | Pendiente |

```gherkin
Característica: Ver estados vacíos y de error claros, con una salida en cada caso
  Escenario 1: Estado vacío
    Dado que no tengo plan
    Cuando abro cualquier vista del análisis
    Entonces veo 24_estado_vacio_sin_plan con mi progreso y «Empezar ahora»
  Escenario 2: Error controlado
    Dado que falla un servicio
    Cuando ocurre el error
    Entonces veo 25_estado_error con un código y «Reintentar», sin detalles técnicos internos
  Escenario 3: Error 404
    Dado que abro una URL inexistente
    Cuando carga la página
    Entonces veo un mensaje amable con el enlace «Volver al inicio»
```
#### EP-09 / HU-027
**Narrativa:** Como **usuario**, quiero **editar los datos de mi cuenta y de mi negocio y poder eliminar mi cuenta**, para **mantener mi información al día y ejercer mis derechos sobre mis datos**.

| MoSCoW | Story Points | Iteración | Responsable | Pantallas | Métricas | Estado |
|---|---|---|---|---|---|---|
| Should | 3 | 5 | César Dionicio | `23_configuracion_cuenta` | — | Pendiente |

```gherkin
Característica: Editar los datos de mi cuenta y de mi negocio y poder eliminar mi cuenta
  Escenario 1: Editar negocio
    Dado que estoy en Configuración › Mi negocio
    Cuando cambio el capital y pulso «Guardar cambios»
    Entonces se guardan y se sugiere regenerar el plan
  Escenario 2: Eliminar cuenta
    Dado que pulso «Eliminar cuenta»
    Cuando confirmo escribiendo mi correo
    Entonces la cuenta pasa a borrado lógico y cierro sesión
  Escenario 3: Confirmación incorrecta
    Dado que escribo mal el correo de confirmación
    Cuando confirmo
    Entonces no se elimina nada y veo «El correo no coincide»
```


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
