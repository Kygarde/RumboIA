# QA · Radar con Google Maps (ADR-027)

Rama: `radar-maps` (sale de `develop`).

## Automático
| Dónde | Qué se verifica |
|---|---|
| Unitarias de inteligencia (`test_fuente_maps.py`) | Llave en JSON o base64; token OAuth reutilizado; cuerpo con `googleMaps` y `latLng`; descarta lugares fuera del radio, sin coordenadas o repetidos; enlace de Google Maps; respaldo al dataset si Vertex falla, sin filtrar el token |
| CI del PR | Los 6 servicios y la web |
| `PROBAR_RADAR.bat` | 1 búsqueda real con la llave del PO |
| `QA_NUBE.bat` | Regresión en la nube con el radar en `maps` |

## Revisión del PO
- [ ] Registrar un emprendedor nuevo en la web y terminar el onboarding con su zona.
- [ ] El Radar muestra lugares reales, cada uno con «Fuente: Google Maps», y sin «Datos de demostración».
- [ ] Posicionamiento, 4P, Promociones y Plan siguen funcionando.

## Resultado
- `PROBAR_RADAR` (08/12/2026): `gemini-2.5-flash` da 404 en Vertex (retirado). La lista de modelos eligió `gemini-3.8-flash`: 10 pastelerías reales a menos de 1,5 km de la Plaza San Martín en 32,1 s.
- Ningún competidor traía el enlace exacto: los títulos de `groundingChunks` no coincidían con los nombres del JSON. Ahora se compara por contención y, si no hay coincidencia, el enlace es una búsqueda de Google Maps por nombre y coordenadas.
- Pendiente: `CONFIGURAR_RENDER`, `QA_NUBE` y revisión del PO en la web.
