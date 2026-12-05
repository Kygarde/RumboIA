"""Prompts que se envían a la IA (Gemini API · GeminiProvider). FakeAIProvider recibe el mismo contexto estructurado,
así las pruebas cubren el mismo contrato que producción. Nunca llevan email, teléfono ni nombre de la persona (RNF-09)."""
from __future__ import annotations

import json

SISTEMA = ("Eres un consultor de marketing para microemprendimientos de Lima, Perú. Respondes en español neutro, "
           "con frases cortas y datos concretos. No inventas cifras: usas solo los datos que recibes.")


def posicionamiento(ctx: dict) -> str:
    return f"""{SISTEMA}

Tarea: escribe la «Lectura de tu posición» en 2 o 3 frases (máximo 60 palabras) para el dueño del negocio.
Menciona el cuadrante, compara su precio promedio con el de la zona en soles y en porcentaje, y sugiere un rumbo.
Si `es_referencial` es true, aclara que hay pocos precios publicados y la lectura es referencial.
Devuelve solo el texto, sin títulos.

Datos:
{json.dumps(ctx, ensure_ascii=False, indent=2)}"""


def diagnostico(ctx: dict) -> str:
    return f"""{SISTEMA}

Tarea: diagnostica las 4P (producto, precio, plaza, promocion) del negocio frente a su competencia.
Para cada P da un puntaje entero de 0 a 10 y de 1 a 3 hallazgos. Cada hallazgo tiene `texto` (qué pasa, máximo
20 palabras) y `evidencia` (el dato comparado que lo prueba, por ejemplo «S/ 52 frente a S/ 65 de la zona»).

Responde SOLO con JSON válido con esta forma exacta:
{{"producto": {{"puntaje": 0, "hallazgos": [{{"texto": "", "evidencia": ""}}]}},
  "precio": {{...}}, "plaza": {{...}}, "promocion": {{...}}}}

Datos:
{json.dumps(ctx, ensure_ascii=False, indent=2)}"""


def plan(ctx: dict) -> str:
    return f"""{SISTEMA}

Tarea: arma el plan estratégico de marketing de 4 semanas del negocio.
- `objetivo`: una meta medible para 30 días (por ejemplo «Conseguir 40 pedidos en 30 días»). `pedidos_meta` es ese número.
- `estrategias`: exactamente 3, cada una de una P distinta (producto, precio, plaza o promocion). Prioriza las P con
  menor puntaje en `diagnostico`. Cada `descripcion` en máximo 12 palabras y con un dato concreto (producto, precio en S/, km).
- `acciones`: de 6 a 10. Cada una con su `p` (una de las 3 estrategias), `semana` (1 a 4), `costo_estimado` en soles y
  `canal` donde se gasta (por ejemplo «Anuncios en Instagram», «Fotos de producto», «Muestras gratis», «Delivery»).
- La suma de `costo_estimado` NO puede superar `limite_acciones` (S/). Ninguna acción puede costar más que `presupuesto_mensual`.
- Respeta `ajustes`: sin_delivery = no uses delivery; ferias = vende en ferias; menos_presupuesto = gasta menos;
  mas_rapido = concentra las acciones en las semanas 1 y 2; otro_objetivo = cambia el tipo de meta. Lee también `comentario`.
- Si hay `version_anterior`, cambia solo lo necesario para cumplir los ajustes.

Responde SOLO con JSON válido con esta forma exacta:
{{"objetivo": "", "pedidos_meta": 0, "estrategias": [{{"p": "", "descripcion": ""}}],
  "acciones": [{{"p": "", "descripcion": "", "semana": 1, "costo_estimado": 0, "canal": ""}}]}}

Datos:
{json.dumps(ctx, ensure_ascii=False, indent=2)}"""


def promociones(ctx: dict) -> str:
    return f"""{SISTEMA}

Tarea: propone de 3 a 5 promociones concretas para atraer clientes que la competencia no está atendiendo.
Cada una con `titulo` (máximo 6 palabras), `justificacion` (el dato de la zona o del catálogo que la respalda, máximo
15 palabras), `tipo` (precio, temporada o clientes_nuevos) y `costo_estimado` en soles (menor que `presupuesto_mensual`).
Incluye al menos una de cada tipo. Si `hay_resenas` es false, usa solo precios y catálogo y no menciones reseñas.

Responde SOLO con JSON válido: {{"promociones": [{{"titulo": "", "justificacion": "", "tipo": "", "costo_estimado": 0}}]}}

Datos:
{json.dumps(ctx, ensure_ascii=False, indent=2)}"""
