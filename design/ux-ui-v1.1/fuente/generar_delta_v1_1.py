# -*- coding: utf-8 -*-
"""Delta UX/UI v1.1: exportación del plan como megaprompt. Reutiliza el generador v1."""
import importlib.util, os, sys
src = sys.argv[1]; out = sys.argv[2]
s = importlib.util.spec_from_file_location("g", src); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
g.P.clear()
g.pantalla(26, "exportar_plan_megaprompt", "Exportar plan como megaprompt", "Emprendedor", "emprendedor",
    "Convertir el plan estratégico aprobado en un megaprompt estructurado que sirva de insumo a otra IA (por ejemplo, la herramienta de contenido de otro equipo).",
    [("Encabezado", "título, subtítulo y chip verde de estado a la derecha", ["Exportar como megaprompt", "Lleva tu plan a cualquier IA para crear contenido, anuncios o un plan de acción detallado", "Plan aprobado"]),
     ("Configuración", "columna izquierda de 4/12: tarjeta con selector de IA destino en cuatro chips (Genérico activo), lista de casillas marcadas de secciones a incluir y selector de tarea", ["IA de destino", "Genérico", "ChatGPT", "Gemini", "Claude", "Secciones a incluir", "Perfil del negocio", "Posicionamiento", "Análisis 4P", "Plan y cronograma", "Presupuesto", "¿Qué le pedirás a la IA?", "Crear calendario de publicaciones"]),
     ("Vista previa", "columna derecha de 8/12: tarjeta con fondo #1C1B29 y texto monoespaciado claro, mostrando el inicio de un megaprompt con encabezados en terracota y contador de palabras arriba a la derecha", ["Vista previa", "1,240 palabras", "# ROL", "Actúa como estratega de marketing para microemprendedores.", "# CONTEXTO DEL NEGOCIO", "Dulce Mía Repostería · Los Olivos, Lima · Gama media", "# PLAN APROBADO", "Objetivo: 40 pedidos en 30 días"]),
     ("Acciones", "fila de botones bajo la vista previa: dos secundarios y uno terracota, más un enlace de historial", ["Copiar al portapapeles", "Descargar .md", "Generar megaprompt", "Ver exportaciones anteriores"]),
     ("Aviso", "caja índigo suave con ícono de candado", ["No incluimos datos personales ni de contacto en el megaprompt."])],
    nota="Pantalla nueva del delta v1.1. Se accede desde el botón «Exportar megaprompt» del plan estratégico (13).")
p26 = g.P[0]
sol = lambda t: g._solo_prompt(t)

edit13_gem = """Edita la imagen adjunta `13_plan_estrategico.png` sin cambiar nada más que lo siguiente:
1. En la tarjeta de cabecera, a la izquierda del chip "Borrador", agrega un botón secundario con borde índigo #2D2A6E, fondo blanco, radio 8 px, ícono de línea de "compartir" y el texto "Exportar megaprompt".
2. Mantén idénticos la barra lateral, los colores, las tipografías, las tarjetas, el cronograma y la barra inferior «¿Te parece este plan?».
Texto en español, nítido y exacto. Relación de aspecto 16:9, 1920x1080."""
edit13_gpt = """[ROL VISUAL]
Edición puntual de una pantalla existente. Adjunta `13_plan_estrategico.png`.

[CAMBIO ÚNICO]
- Zona: tarjeta de cabecera del plan, a la izquierda del chip «Borrador».
- Agregar: botón secundario (borde 1px #2D2A6E, fondo #FFFFFF, radio 8px, alto 40px, ícono Lucide "share" 16px) con el texto exacto «Exportar megaprompt».

[RESTRICCIONES NEGATIVAS]
- NO cambiar ningún otro elemento, color, texto ni posición.
- NO regenerar la pantalla completa; conservar 1920x1080, 16:9."""

md = f"""# Delta UX/UI v1.1 · Exportar plan como megaprompt

Proyecto **Rumbo** · Reconciliación sobre UX/UI v1 · Estado: **pendiente de VISTO BUENO**.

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
**Rol:** {p26['rol']}  
**Objetivo UX:** {p26['objetivo']}

### Prompt para Gemini
```text
{sol(g.prompt_gemini(p26))}
```

### Prompt para ChatGPT
```text
{sol(g.prompt_chatgpt(p26))}
```

---

## 13_plan_estrategico · Ajuste (edición de la imagen existente)

**GUARDAR IMAGEN EDITADA COMO:** `13_plan_estrategico.png` (reemplaza la v1)

### Prompt para Gemini
```text
{edit13_gem}
```

### Prompt para ChatGPT
```text
{edit13_gpt}
```
"""
open(out, "w", encoding="utf-8").write(md)
print("ok")
