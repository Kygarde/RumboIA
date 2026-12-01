# Rumbo · Plan estratégico de marketing automatizado

Proyecto del curso **Desarrollo Adaptativo e Integrado** (UNI, 2026-2).

## Estructura del repositorio
```
TRABAJOFINALRAMOS/
├── README.md                          ← este archivo
├── 00_CONTEXTO_PROYECTO.md            ← alcance, roles, monetización, feedback del profesor
├── megapromptdeverdad.md              ← reglas de trabajo con Claude
├── design/
│   ├── ux-ui-v1/                      ← Iteración 0
│   │   ├── 00_MAPA_PANTALLAS_Y_GUIA_ESTILO.md
│   │   ├── UX_UI_Prompts_Gemini.zip
│   │   ├── UX_UI_Prompts_ChatGPT.zip
│   │   ├── UX_UI_Todos_los_Prompts.md
│   │   └── fuente/generar_zips_uxui.py   ← regenera los .zip y el .md único
│   └── ux-ui-v1.1/                    ← delta: exportar plan como megaprompt
│       ├── UX_UI_Delta_v1.1_Prompts.md
│       └── fuente/                    ← generador del delta + render HTML de 13 y 26
├── Rumbo_25_pantallas_ChatGPT/        ← imágenes oficiales 01–26 (referencia visual)
├── docs/                              ← documentos vivos 01–08
│   ├── arquitectura/                  ← diagramas de componentes y de secuencia (.mmd + .png)
│   ├── modelo_datos/                  ← esquema_v1.sql, pruebas_esquema.sql, diagramas ER
│   └── _fuente/                       ← datos y generador de los docs (python generar_docs.py)
├── contracts/                         ← OpenAPI del gateway + JSON Schema de 19 eventos
├── backend/                           ← desde Iteración 2
└── frontend/                          ← desde Iteración 2
```

## Estado
| Iteración | Estado |
|---|---|
| 0 · UX/UI v1 | Aprobada |
| 0 · Delta v1.1 (megaprompt) | Aprobada |
| 1A · HU, RNF, métricas, stack | Aprobada |
| 1B · Arquitectura y modelo de datos | Entregada, pendiente de VISTO BUENO |
| 2 · Base, autenticación y telemetría | Bloqueada |

## Regenerar los paquetes de prompts
```bash
cd design/ux-ui-v1/fuente
python generar_zips_uxui.py
```

## Nube
GCP solo para la capa de IA (capa gratuita y créditos de estudiante). El servicio concreto se define en la Iteración 1A.
