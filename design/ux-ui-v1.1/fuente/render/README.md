# Render de pantallas v1.1

Genera `13_plan_estrategico.png` (con el botón «Exportar megaprompt») y `26_exportar_plan_megaprompt.png` a 1920x1080.

Requisitos: Python 3, `pip install playwright` y `playwright install chromium`; fuente Inter instalada.
Antes de ejecutar, copia la 13 original como `base13.png` en esta carpeta y cambia `executable_path` en `build.py` (o bórralo para usar el Chromium de Playwright).

```bash
python build.py   # salida en ./out/
```
