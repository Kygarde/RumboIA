"""Prompts que se envían a la IA (Vertex AI · Gemini Flash). FakeAIProvider recibe el mismo contexto estructurado,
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
