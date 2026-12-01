"""FakeAIProvider: respuestas deterministas calculadas a partir del mismo contexto que recibiría Gemini.
Sirve para el QA y la demo sin gastar créditos de GCP (guía docs/guias/GCP_VERTEX_AI.md). Devuelve texto y JSON
con el mismo formato que se le pide a la IA real, así el servicio valida igual en ambos casos.

Marca de QA: si el nombre del negocio contiene «#falla-ia», el diagnóstico devuelve JSON inválido en el primer
intento del análisis (dos veces: el intento normal y el reintento) para probar HU-012 esc. 3."""
from __future__ import annotations

import json
import time

from app.services.entidades import RespuestaIA

MARCA_FALLA = "#falla-ia"
NOMBRE_CANAL = {"instagram": "Instagram", "whatsapp": "WhatsApp", "ferias": "ferias", "tienda": "tienda física",
                "delivery": "apps de delivery"}
NOMBRE_CUADRANTE = {"premium": "Premium", "valor": "Valor", "economico": "Económico", "riesgo": "Riesgo"}


def _soles(v: float | None) -> str:
    return "—" if v is None else f"S/ {round(float(v)):,}"


def _pct(a: float, b: float) -> int:
    return round(abs(a - b) / b * 100) if b else 0


class FakeAIProvider:
    modelo = "fake-gemini-flash"

    def __init__(self, demora_s: float = 0.0) -> None:
        self._demora = demora_s

    def generar(self, tipo: str, prompt: str, contexto: dict) -> RespuestaIA:
        if self._demora:
            time.sleep(self._demora)
        if tipo == "posicionamiento":
            texto = self._lectura(contexto)
        elif tipo == "diagnostico":
            if MARCA_FALLA in (contexto.get("negocio") or contexto.get("nombre_negocio") or "") and contexto.get("intento_analisis") == 1:
                texto = '{"producto": {"puntaje": "siete"'  # JSON roto a propósito
            else:
                texto = json.dumps(self._diagnostico(contexto), ensure_ascii=False)
        else:
            raise ValueError(f"Tipo de llamada no soportado: {tipo}")
        return RespuestaIA(texto=texto, modelo=self.modelo, tokens_in=len(prompt) // 4, tokens_out=len(texto) // 4)

    # ------------------------------------------------------------------ HU-011 esc. 2
    @staticmethod
    def _lectura(c: dict) -> str:
        cuad = c["cuadrante"]
        propio, zona = c.get("precio_promedio_propio"), c.get("precio_promedio_zona")
        frases = []
        gama = {"premium": "gama alta", "valor": "gama media-baja con buena calidad", "economico": "gama económica",
                "riesgo": "gama alta sin respaldo de calidad"}[cuad]
        frases.append(f"Estás en el cuadrante {NOMBRE_CUADRANTE[cuad]}: {gama} frente a tu zona.")
        if propio and zona:
            dif = _pct(propio, zona)
            if propio < zona * 0.97:
                frases.append(f"Tu precio promedio ({_soles(propio)}) está {dif}% por debajo del de la zona ({_soles(zona)}): "
                              f"hay espacio para subir entre {max(3, dif // 2)}% y {max(5, dif)}% si cuidas la calidad.")
            elif propio > zona * 1.03:
                frases.append(f"Tu precio promedio ({_soles(propio)}) está {dif}% por encima del de la zona ({_soles(zona)}): "
                              "necesitas mostrar por qué vales más (fotos, reseñas, presentación).")
            else:
                frases.append(f"Tu precio promedio ({_soles(propio)}) está al nivel de la zona ({_soles(zona)}): "
                              "compites por diferenciación, no por precio.")
        if c.get("es_referencial"):
            frases.append(f"Es una lectura referencial: solo {c.get('competidores_con_precio', 0)} competidores publican precios.")
        return " ".join(frases[:3])

    # ------------------------------------------------------------------ HU-012
    @staticmethod
    def _diagnostico(c: dict) -> dict:
        productos = c.get("productos", [])
        margenes = [p["margen_pct"] for p in productos if p.get("margen_pct") is not None]
        m = sum(margenes) / len(margenes) if margenes else 0
        # Producto
        pp = 8 if m >= 50 else 7 if m >= 40 else 6 if m >= 30 else 5 if m >= 20 else 4 if m >= 0 else 2
        pp = min(10, pp + (1 if len(productos) >= 3 else 0))
        h_prod = [{"texto": f"Tu margen promedio es de {round(m)}%",
                   "evidencia": f"Promedio de {len(productos)} producto(s): (precio − costo) ÷ precio"}]
        perdida = [p for p in productos if p["precio"] < p["costo"]]
        if perdida:
            p = perdida[0]
            h_prod.append({"texto": f"«{p['nombre']}» se vende a pérdida",
                           "evidencia": f"Costo {_soles(p['costo'])} frente a precio {_soles(p['precio'])}"})
            pp = max(1, pp - 2)
        elif productos:
            mejor = max(productos, key=lambda p: p.get("margen_pct") or 0)
            h_prod.append({"texto": f"«{mejor['nombre']}» es tu producto más rentable",
                           "evidencia": f"Margen de {round(mejor['margen_pct'] or 0)}%"})
        # Precio
        propio, zona, n = c.get("precio_promedio_propio"), c.get("precio_promedio_zona"), c.get("competidores_con_precio", 0)
        if propio and zona:
            dif = _pct(propio, zona)
            if propio < zona * 0.9:
                pr, txt = 6, f"Tu precio está {dif}% por debajo del promedio de la zona"
            elif propio > zona * 1.25:
                pr, txt = 4, f"Tu precio está {dif}% por encima del promedio de la zona"
            elif propio > zona * 1.1:
                pr, txt = 5, f"Tu precio está {dif}% por encima del promedio de la zona"
            else:
                pr, txt = 7, f"Tu precio está alineado con la zona ({dif}% de diferencia)"
            h_precio = [{"texto": txt, "evidencia": f"{_soles(propio)} frente a {_soles(zona)} de {n} competidores con precio publicado"}]
        else:
            pr = 5
            h_precio = [{"texto": "No hay suficientes precios publicados para comparar",
                         "evidencia": f"{n} competidores publican precios en tu radio"}]
        # Plaza
        canales = c.get("canales", [])
        cerca, total = c.get("competidores_a_menos_de_1km", 0), c.get("competidores", 0)
        pl = max(1, min(9, 3 + 2 * len(canales) - (1 if cerca >= 5 else 0)))
        nombres = ", ".join(NOMBRE_CANAL.get(x, x) for x in canales) or "ningún canal"
        h_plaza = [{"texto": f"Vendes por {len(canales)} canal(es): {nombres}",
                    "evidencia": f"{cerca} de {total} competidores están a menos de 1 km de ti"}]
        if "delivery" not in canales:
            h_plaza.append({"texto": "No usas apps de delivery", "evidencia": "Canales registrados en tu perfil"})
        # Promoción
        capital, presupuesto = c.get("capital") or 0, c.get("presupuesto_mensual") or 0
        ratio = presupuesto / capital * 100 if capital else 0
        po = 2 if presupuesto == 0 else 4 if ratio < 5 else 6 if ratio <= 20 else 3
        if "instagram" in canales:
            po = min(10, po + 1)
        h_promo = [{"texto": f"Destinas {round(ratio)}% de tu capital a marketing cada mes",
                    "evidencia": f"{_soles(presupuesto)} de {_soles(capital)}" + (" (el tope recomendado es 20%)" if ratio > 20 else "")}]
        if c.get("calificacion_promedio_zona"):
            h_promo.append({"texto": "Tus reseñas serán clave para competir",
                            "evidencia": f"La zona tiene {c['calificacion_promedio_zona']} ★ en promedio"})
        return {"producto": {"puntaje": pp, "hallazgos": h_prod}, "precio": {"puntaje": pr, "hallazgos": h_precio},
                "plaza": {"puntaje": pl, "hallazgos": h_plaza}, "promocion": {"puntaje": po, "hallazgos": h_promo}}
