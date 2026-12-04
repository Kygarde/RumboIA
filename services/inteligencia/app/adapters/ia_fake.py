"""FakeAIProvider: respuestas deterministas calculadas a partir del mismo contexto que recibiría Gemini.
Sirve para el QA y la demo sin gastar créditos de GCP (guía docs/guias/GCP_VERTEX_AI.md). Devuelve texto y JSON
con el mismo formato que se le pide a la IA real, así el servicio valida igual en ambos casos.

Marca de QA: si el nombre del negocio contiene «#falla-ia», el diagnóstico devuelve JSON inválido en el primer
intento del análisis (dos veces: el intento normal y el reintento) para probar HU-012 esc. 3.

Plan (HU-013 y HU-014): elige las 3 P con menor puntaje, arma acciones por semana con datos del catálogo y reparte
`limite_acciones` entre ellas. Lee `ajustes` y `comentario` como lo haría Gemini (sin delivery → ferias, etc.).
`variante` (número de versión) cambia la redacción al regenerar."""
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
        elif tipo == "plan":
            texto = json.dumps(_plan(contexto), ensure_ascii=False)
        elif tipo == "promociones":
            texto = json.dumps({"promociones": _promociones(contexto)}, ensure_ascii=False)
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


# ====================================================================== Iteración 3C · plan y promociones
TEMPORADA = {12: "navideño", 1: "de verano", 2: "de verano", 3: "de verano", 5: "del Día de la Madre", 6: "del Día del Padre",
             7: "de Fiestas Patrias", 10: "de Halloween"}
TIPOS_OBJETIVO = ("primeras_ventas", "clientes_frecuentes", "subir_precio")


def _cinco(v: float) -> int:
    return int(round(v / 5) * 5)


def _repartir(total: int, pesos: list[float]) -> list[int]:
    """Reparte un total entero según pesos (método del mayor resto): la suma da exactamente el total."""
    if total <= 0 or not pesos:
        return [0] * len(pesos)
    s = sum(pesos)
    crudos = [total * w / s for w in pesos]
    base = [int(x) for x in crudos]
    for i in sorted(range(len(pesos)), key=lambda i: crudos[i] - base[i], reverse=True)[: total - sum(base)]:
        base[i] += 1
    return base


def _plan(c: dict) -> dict:
    ajustes = set(c.get("ajustes", []))
    var = int(c.get("variante", 1)) - 1
    productos = sorted(c.get("productos") or [{"nombre": "tu producto", "costo": 0, "precio": 0, "margen_pct": 0}],
                       key=lambda p: -(p.get("margen_pct") or 0))
    mejor, barato = productos[0], min(productos, key=lambda p: p["precio"])
    segundo = productos[1] if len(productos) > 1 else productos[0]
    distrito, radio = c.get("distrito") or "tu distrito", c.get("radio_km") or 2
    canales = set(c.get("canales", []))
    mes = int(c.get("mes_numero") or 12)
    temporada = TEMPORADA.get(mes, "del mes")
    propio, zona = c.get("precio_promedio_propio") or mejor["precio"], c.get("precio_promedio_zona")
    sin_delivery = "sin_delivery" in ajustes or "ferias" in ajustes

    diag = c.get("diagnostico", {})
    orden = sorted(("producto", "precio", "plaza", "promocion"), key=lambda p: (diag.get(p, 5), ("producto", "precio", "plaza", "promocion").index(p)))
    elegidas = orden[:3] if var % 2 == 0 else orden[1:4]
    if "ferias" in ajustes and "plaza" not in elegidas:
        elegidas = elegidas[:2] + ["plaza"]

    combo = _cinco((mejor["precio"] + segundo["precio"]) * 0.85)
    est: dict[str, str] = {}
    acc: list[tuple[str, int, str, str, float]] = []   # (p, semana, descripción, canal, peso)
    for p in elegidas:
        if p == "producto":
            if var % 2 == 0:
                est[p] = f"destacar «{mejor['nombre']}» como producto estrella"
                acc += [(p, 1, f"Tomar fotos de «{mejor['nombre']}» con luz natural y fondo limpio", "Fotos de producto", 3),
                        (p, 2, f"Fijar «{mejor['nombre']}» en Instagram y en el catálogo de WhatsApp", "Fotos de producto", 1)]
            else:
                est[p] = f"lanzar «{mejor['nombre']}» en tamaño mini para que lo prueben"
                acc += [(p, 1, f"Probar la versión mini de «{mejor['nombre']}» y calcular su costo", "Muestras gratis", 1),
                        (p, 2, f"Regalar la versión mini de «{mejor['nombre']}» en los primeros pedidos", "Muestras gratis", 2)]
        elif p == "precio":
            if var % 2 == 0 or not zona:
                est[p] = f"combo {temporada} S/ {combo}"
                acc += [(p, 1, f"Armar el combo {temporada} con «{mejor['nombre']}» y «{segundo['nombre']}» a S/ {combo}", "Muestras gratis", 1),
                        (p, 2, f"Pautar el combo {temporada} en Instagram para {distrito}", "Anuncios en Instagram", 3),
                        (p, 3, "Repetir la pauta con fotos de clientes reales", "Anuncios en Instagram", 2),
                        (p, 4, "Recordar el combo en historias de Instagram a quienes ya compraron", "Anuncios en Instagram", 1)]
            elif propio < zona:
                nuevo = _cinco(mejor["precio"] * 1.08) or mejor["precio"]
                est[p] = f"subir «{mejor['nombre']}» a S/ {nuevo}, aún bajo la zona"
                acc += [(p, 1, f"Mejorar la presentación de «{mejor['nombre']}» antes de subir el precio", "Fotos de producto", 2),
                        (p, 2, f"Publicar el nuevo precio de S/ {nuevo} con fotos nuevas", "Anuncios en Instagram", 2),
                        (p, 4, "Medir si bajaron los pedidos y ajustar", "Anuncios en Instagram", 1)]
            else:
                est[p] = f"precio de entrada: «{barato['nombre']}» a S/ {barato['precio']:g}"
                acc += [(p, 1, f"Mostrar «{barato['nombre']}» como primera compra", "Anuncios en Instagram", 2),
                        (p, 2, f"Pautar «{barato['nombre']}» para nuevos clientes en {distrito}", "Anuncios en Instagram", 3),
                        (p, 4, "Ofrecer subir al producto estrella en la segunda compra", "Anuncios en Instagram", 1)]
        elif p == "plaza":
            if sin_delivery:
                est[p] = f"vender en una feria de {distrito} cada fin de semana"
                acc += [(p, 2, f"Reservar un stand en una feria de {distrito}", "Stand en feria", 3),
                        (p, 3, "Llevar degustaciones al stand y pedir el WhatsApp de cada cliente", "Muestras gratis", 1),
                        (p, 4, "Repetir la feria con los productos que más se vendieron", "Stand en feria", 2)]
            elif "delivery" not in canales:
                km = f"{radio:g}".replace(".", ",")
                est[p] = f"activar delivery en {km} km"
                acc += [(p, 2, "Afiliarte a una app de delivery con tus 3 productos más vendidos", "Delivery", 1),
                        (p, 3, f"Ofrecer delivery gratis en {km} km sobre S/ {combo}", "Delivery", 2),
                        (p, 4, "Revisar los pedidos por delivery y ajustar la zona", "Delivery", 1)]
            else:
                est[p] = "vender por WhatsApp con catálogo y horario fijo"
                acc += [(p, 2, "Armar el catálogo de WhatsApp Business con precios", "WhatsApp Business", 1),
                        (p, 3, "Publicar el horario de pedidos en tus estados", "WhatsApp Business", 1)]
        else:
            est[p] = "publicar 3 veces por semana con fotos reales"
            acc += [(p, s, f"Publicar 3 veces e impulsar 1 post en Instagram (semana {s})", "Anuncios en Instagram", 1) for s in (1, 2, 3, 4)]

    if "mas_rapido" in ajustes:
        acc = [(p, 1 if s <= 2 else 2, d, can, w) for p, s, d, can, w in acc]
    costos = _repartir(int(c.get("limite_acciones") or 0), [w for *_, w in acc])

    # Meta: lo que se podría vender con el retorno alto entre el precio promedio, con un mínimo de 10 pedidos
    tope, precio_prom = float(c.get("tope_inversion") or 0), float(propio or 1)
    n = max(10, round(tope * 3.2 / precio_prom)) if precio_prom else 10
    tipo = c.get("objetivo_onboarding") or "primeras_ventas"
    if "otro_objetivo" in ajustes:
        tipo = TIPOS_OBJETIVO[(TIPOS_OBJETIVO.index(tipo) + 1) % 3] if tipo in TIPOS_OBJETIVO else "clientes_frecuentes"
    if tipo == "clientes_frecuentes":
        n = max(5, round(n * 0.4))
        objetivo = f"Lograr que {n} clientes vuelvan a comprar en 30 días"
    elif tipo == "subir_precio":
        objetivo = f"Vender {n} pedidos con un precio promedio de S/ {_cinco(precio_prom * 1.08)} en 30 días"
    else:
        objetivo = f"Conseguir {n} pedidos en 30 días"
    if "mas_rapido" in ajustes:
        objetivo += ", con resultados desde la semana 1"
    return {"objetivo": objetivo, "pedidos_meta": n,
            "estrategias": [{"p": p, "descripcion": est[p]} for p in elegidas],
            "acciones": [{"p": p, "descripcion": d, "semana": s, "costo_estimado": k, "canal": can}
                         for (p, s, d, can, _), k in zip(acc, costos, strict=True)]}


def _promociones(c: dict) -> list[dict]:
    productos = sorted(c.get("productos") or [], key=lambda p: -(p.get("margen_pct") or 0))
    if not productos:
        productos = [{"nombre": "tu producto", "costo": 10, "precio": 20, "margen_pct": 50}]
    mejor = productos[0]
    segundo = productos[1] if len(productos) > 1 else mejor
    barato = min(productos, key=lambda p: p["precio"])
    temporada = TEMPORADA.get(int(c.get("mes_numero") or 12), "del mes")
    tope = float(c.get("presupuesto_mensual") or 0) or 50
    out = []
    mas_caros, n = c.get("competidores_mas_caros", 0), c.get("competidores_con_precio", 0)
    just = (f"{mas_caros} de {n} competidores cobran más que tú: el combo te hace más atractivo" if mas_caros
            else "Tu precio está sobre la zona: el combo baja el costo de la primera compra")
    out.append({"titulo": f"Combo {temporada}", "justificacion": just, "tipo": "precio",
                "costo_estimado": min(tope, _cinco(mejor["costo"] + segundo["costo"]) or 20)})
    out.append({"titulo": f"2x1 en {barato['nombre']} los martes",
                "justificacion": f"«{barato['nombre']}» tiene {round(barato.get('margen_pct') or 0)}% de margen: aguanta un 2x1 semanal",
                "tipo": "temporada", "costo_estimado": min(tope, _cinco(barato["costo"] * 4) or 20)})
    peor = c.get("competidor_peor_calificado")
    if c.get("hay_resenas") and peor:
        out.append({"titulo": "Muestra gratis para nuevos clientes",
                    "justificacion": f"{peor['nombre']} tiene {str(peor['calificacion']).replace('.', ',')} ★: hay clientes buscando otra opción",
                    "tipo": "clientes_nuevos", "costo_estimado": min(tope, max(15, _cinco(mejor["costo"] * 2)))})
        out.append({"titulo": "Descuento por dejar tu reseña",
                    "justificacion": f"La zona promedia {str(c.get('calificacion_promedio_zona')).replace('.', ',')} ★: tus reseñas te harán visible",
                    "tipo": "clientes_nuevos", "costo_estimado": min(tope, 20)})
    else:
        out.append({"titulo": "Primera compra con 10% menos",
                    "justificacion": f"Tu precio promedio es S/ {round(c.get('precio_promedio_propio') or mejor['precio'])}: el 10% acerca a nuevos clientes",
                    "tipo": "clientes_nuevos", "costo_estimado": min(tope, _cinco(mejor["precio"] * 0.1 * 6) or 15)})
    return out
