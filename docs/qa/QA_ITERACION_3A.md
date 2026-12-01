# QA · Iteración 3A: Onboarding en 4 pasos

Rama: `iteracion-3a` · Responsable de QA: Giancarlo Aguirre (PO) · Fecha de entrega: 01/12/2026
Historias: HU-005, HU-006, HU-007 y HU-008 · Pantallas: 04, 05, 06, 07 y 24 · Servicio nuevo: `svc-negocio` (puerto 8002)

## 1. Cómo levantarlo

Doble clic en **`INICIAR_RUMBO.bat`**. El script:
1. reconstruye los contenedores, ahora con `negocio`;
2. espera a que respondan el gateway (8000), `negocio` (8002) y la web (3000);
3. corre el QA automático de la Iteración 2 (regresión) y el de la 3A. Los resultados quedan en `logs\qa_iteracion_2.log` y `logs\qa_iteracion_3a.log`.

No hace falta borrar la base de datos. El esquema `negocio` y su rol ya existen desde la Iteración 2; su migración corre sola al arrancar el contenedor.

| Qué | URL |
|---|---|
| Web | http://localhost:3000 |
| Swagger de svc-negocio | http://localhost:8002/docs |

### Credenciales
Las mismas de la Iteración 2 (`emprendedor@rumbo.pe` / `Rumbo2026!`). Para ver el flujo completo desde cero, **crea una cuenta nueva de emprendedor**: al registrarte entras directo al paso 1.

### Ver los datos guardados
```powershell
docker compose -f infra/docker-compose.yml exec postgres psql -U postgres -d rumbo -c "select nombre, distrito, onboarding_paso, onboarding_completado_at from negocio.negocios"
docker compose -f infra/docker-compose.yml exec postgres psql -U postgres -d rumbo -c "select nombre, costo, precio, margen_pct from negocio.productos where deleted_at is null"
docker compose -f infra/docker-compose.yml exec postgres psql -U postgres -d rumbo -c "select tipo, count(*) from telemetria.eventos group by 1"
```

### Pruebas unitarias (sin Docker)
```powershell
pip install -e "packages/rumbo_common[fastapi,test]" -e "services/negocio[test]"
cd services/negocio; pytest tests/unit --cov
```
Resultado en el entorno de desarrollo: **35 pruebas pasan** (servicio, reglas, IDOR y eventos).

## 2. Checklist visual por Historia de Usuario

### HU-005 · Perfil del negocio (pantalla 04)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-005-1 | Registra un emprendedor nuevo. Llena nombre, distrito, «¿Desde cuándo vendes?» y elige 2 canales. Pulsa «Continuar». | Pasa al «Paso 2 de 4». La primera barra queda verde. |
| QA-005-2 | En el paso 1, deja vacío el nombre o el distrito y pulsa «Continuar». | El campo se marca en rojo con «Este dato es obligatorio». No avanza. |
| QA-005-3 | Completa el paso 1, cierra la pestaña y vuelve a entrar a http://localhost:3000/login. | En Inicio aparece «Continuar donde lo dejé · Llevas 1 de 4 pasos». Al pulsarlo vuelves al paso 1 con tus datos ya cargados. |

### HU-006 · Catálogo (pantalla 05)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-006-1 | Agrega «Torta de chocolate» con costo 38 y precio 65. | Aparece en la tabla con margen **42%** en verde. |
| QA-006-2 | Agrega un producto con precio menor al costo (costo 20, precio 15). | El margen sale en rojo con «Estás vendiendo a pérdida», en el formulario y en la tabla. |
| QA-006-3 | Elimina todos los productos (ícono de papelera) y pulsa «Continuar». | Aparece «Agrega al menos 1 producto». No avanza. |
| Extra | Edita un producto (ícono de lápiz). | Se guardan los cambios y el margen se recalcula. |

### HU-007 · Capital y meta (pantalla 06)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-007-1 | Capital 1500, mueve el control a S/ 300, elige «Mis primeras ventas» y pulsa «Continuar». | Pasa al paso 4. |
| QA-007-2 | Pon el presupuesto en S/ 500 y luego cambia el capital a 300. Pulsa «Continuar». | Aparece «El presupuesto no puede superar tu capital». No avanza. |
| QA-007-3 | Escribe `-5` o `mil` en capital y sal del campo. | El campo se marca en rojo con «Ingresa un monto válido en soles». |

### HU-008 · Zona de competencia (pantalla 07)
| Caso | Pasos | Resultado esperado |
|---|---|---|
| QA-008-1 | Toca el mapa para poner el pin, deja el radio en 2 km y pulsa «Generar mi plan». | Vuelve a Inicio con «Onboarding completo» y el resumen de tus datos. |
| QA-008-2 | Mueve el control de radio a los extremos. | No baja de 0,5 km ni sube de 10 km. El círculo del mapa cambia de tamaño. |
| QA-008-3 | En el paso 4 pulsa «Prefiero escribir mi distrito» (o desconecta el internet antes de abrir el paso). | Aparece el selector de distrito y puedes generar el plan sin mapa. |

### Seguridad y regresión
| Caso | Qué valida | Cómo |
|---|---|---|
| QA-003-2 | IDOR: un emprendedor no puede editar ni borrar productos de otro. | Automático (`qa_iteracion_3a.py`). Responde 404, igual que un id inexistente. |
| QA-003-3b | Un aliado no puede entrar a `/negocio`. | Automático (403). En la web, el aliado que abre `/onboarding` vuelve a su panel. |
| A-01 | `OnboardingCompletado` llega a telemetría por el bus. | Automático. También en `/admin`: el embudo muestra «Onboarding completo». |
| Iteración 2 | Registro, login, roles, logout y métricas siguen funcionando. | `qa_iteracion_2.py` se vuelve a correr completo. |

## 3. Notas de alcance
- **Fotos de productos:** por ahora se pega un enlace (opcional). Si no hay foto, se muestra la inicial del producto. Subir archivos necesita almacenamiento de objetos; queda para la Iteración 5.
- **Mapa:** Leaflet + OpenStreetMap, cargados desde internet. Si no cargan en 8 s, se usa el distrito (HU-008 esc. 3). Sin internet se usa siempre el distrito.
- **«Generar mi plan»:** guarda la zona y publica `OnboardingCompletado` con el resumen de los datos. El escaneo de competencia y el plan (svc-inteligencia, pantalla 08) llegan en la Iteración 3B.

## 4. Resultado
- QA automático en la PC del PO (01/12/2026): **17/17 casos de la 3A pasan** y **15/15 de regresión de la Iteración 2** (A-09 = 218 ms, A-11 = 0%).
- A-01 medido por primera vez: 14.3% (1 de 7 emprendedores de prueba completó el onboarding).
- Revisión visual del checklist: **VISTO BUENO del PO (01/12/2026)**. Iteración 3A aprobada.
