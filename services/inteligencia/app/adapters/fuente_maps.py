"""Radar con datos reales: Gemini en Vertex AI con Grounding with Google Maps (ADR-027).

- Solo librería estándar + PyJWT (ya viene con rumbo-common): la cuenta de servicio firma un JWT y lo cambia por un
  token OAuth de 1 hora. La llave llega por la variable GCP_SA_JSON (JSON o base64) y nunca se escribe ni se registra.
- Un escaneo = 1 «grounded prompt» de Vertex. Se pide JSON en el texto (con herramientas no hay salida estructurada)
  y se valida; las coordenadas fuera del radio o ausentes se descartan.
- Los enlaces de Google Maps (groundingChunks) se guardan en fuente_ref para mostrar la atribución que exige Google.
- Precio: Maps da un nivel ($ a $$$$), no soles. Se estima contra el precio del negocio (ver NIVEL_PRECIO).
- Si algo falla, FuenteConRespaldo usa el dataset semilla y la web vuelve a mostrar «Datos de demostración»."""
from __future__ import annotations

import base64
import json
import logging
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal

import jwt

from app.services.entidades import Competidor
from app.services.puertos import FuenteNoDisponible
from app.services.reglas import distancia_km

log = logging.getLogger(__name__)
URL_TOKEN = "https://oauth2.googleapis.com/token"
URL_VERTEX = ("https://aiplatform.googleapis.com/v1/projects/{proyecto}/locations/{ubicacion}"
              "/publishers/google/models/{modelo}:generateContent")
ALCANCE = "https://www.googleapis.com/auth/cloud-platform"
NIVEL_PRECIO = {1: 0.75, 2: 1.0, 3: 1.35, 4: 1.8}   # factor sobre el precio promedio del negocio
MAX_COMPETIDORES = 20
RUBROS = {"reposteria": "pastelerías, reposterías y tiendas de postres", "postres": "pastelerías, reposterías y tiendas de postres"}


class ErrorVertex(FuenteNoDisponible):
    """Vertex o el token fallaron. Hereda de FuenteNoDisponible para que el respaldo actúe."""


def leer_llave(texto: str) -> dict:
    """Acepta el JSON de la cuenta de servicio tal cual o en base64 (así cabe en una variable de entorno)."""
    texto = (texto or "").strip()
    if not texto:
        raise ValueError("Falta GCP_SA_JSON")
    if not texto.startswith("{"):
        texto = base64.b64decode(texto).decode("utf-8")
    llave = json.loads(texto)
    faltan = {"client_email", "private_key", "token_uri"} - set(llave)
    if faltan:
        raise ValueError("GCP_SA_JSON no es una llave de cuenta de servicio (faltan " + ", ".join(sorted(faltan)) + ")")
    return llave


def prompt_radar(rubro: str, radio_km: float) -> str:
    que = RUBROS.get(rubro, rubro.replace("_", " "))
    return (
        f"Usa Google Maps. Busca {que} que estén a menos de {radio_km:g} km de la ubicación indicada "
        f"(como máximo {MAX_COMPETIDORES}, primero los más cercanos). Responde SOLO un arreglo JSON, sin texto extra, "
        'con objetos {"nombre": str, "lat": float, "lng": float, "calificacion": float|null, '
        '"num_resenas": int|null, "nivel_precio": 1|2|3|4|null}. No inventes lugares: solo los que encuentres en Google Maps.')


def extraer_json(texto: str) -> list[dict]:
    m = re.search(r"\[.*\]", texto or "", re.S)
    if not m:
        raise ErrorVertex("Vertex no devolvió una lista JSON")
    try:
        datos = json.loads(m.group(0))
    except ValueError as e:
        raise ErrorVertex("La lista de Vertex no es JSON válido") from e
    return [d for d in datos if isinstance(d, dict)]


def _normal(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def enlace_de(nombre: str, fuentes: list[dict], lat: float, lng: float) -> str:
    """Enlace para la atribución «Fuente: Google Maps». Primero el del groundingChunk con el mismo nombre (o uno que lo
    contenga); si no hay, una búsqueda de Google Maps por nombre y coordenadas, que también lleva al lugar."""
    clave = _normal(nombre)
    for f in fuentes:
        titulo = _normal(f.get("title", ""))
        if f.get("uri") and titulo and (titulo == clave or titulo in clave or clave in titulo):
            return f["uri"]
    consulta = urllib.parse.quote(f"{nombre} {lat:.6f},{lng:.6f}")
    return f"https://www.google.com/maps/search/?api=1&query={consulta}"


def a_competidores(items: list[dict], fuentes: list[dict], lat: float, lng: float, radio_km: float,
                   precio_ref: float | None) -> list[Competidor]:
    """Valida lo que devolvió el modelo y le pega el enlace de Google Maps para la atribución."""
    vistos, out = set(), []
    for it in items:
        nombre = str(it.get("nombre") or "").strip()[:120]
        try:
            la, lo = float(it["lat"]), float(it["lng"])
        except (KeyError, TypeError, ValueError):
            continue
        d = distancia_km((lat, lng), (la, lo))
        clave = _normal(nombre)
        if not nombre or clave in vistos or d > radio_km:
            continue
        vistos.add(clave)
        nivel = it.get("nivel_precio")
        precio = (Decimal(str(round((precio_ref or 45.0) * NIVEL_PRECIO[nivel])))
                  if isinstance(nivel, int) and nivel in NIVEL_PRECIO else None)
        calif = it.get("calificacion")
        resenas = it.get("num_resenas")
        out.append(Competidor(
            nombre=nombre, lat=round(la, 6), lng=round(lo, 6), distancia_km=round(d, 2), precio_promedio=precio,
            calificacion=round(float(calif), 1) if isinstance(calif, (int, float)) and 0 < calif <= 5 else None,
            num_resenas=int(resenas) if isinstance(resenas, int) and resenas >= 0 else None,
            fuente_ref=enlace_de(nombre, fuentes, la, lo)[:255]))
    return sorted(out, key=lambda c: c.distancia_km)[:MAX_COMPETIDORES]


class FuenteMapsGrounding:
    nombre = "maps_grounding"

    def __init__(self, llave_json: str, proyecto: str, ubicacion: str = "global", modelo: str = "gemini-2.5-flash",
                 timeout_s: float = 90, abrir=urllib.request.urlopen, reloj=time.time) -> None:
        self._llave = leer_llave(llave_json)
        if not proyecto:
            raise ValueError("Falta GCP_PROYECTO")
        self.modelo = modelo
        self._url = URL_VERTEX.format(proyecto=proyecto, ubicacion=ubicacion, modelo=modelo)
        self._timeout, self._abrir, self._reloj = timeout_s, abrir, reloj
        self._token, self._vence, self._candado = "", 0.0, threading.Lock()
        self.ultimas_fuentes: list[dict] = []   # groundingChunks de la última búsqueda (diagnóstico de PROBAR_RADAR)

    # ------------------------------------------------------------------ token OAuth de la cuenta de servicio
    def _token_vigente(self) -> str:
        with self._candado:
            if self._token and self._reloj() < self._vence - 60:
                return self._token
            ahora = int(self._reloj())
            asercion = jwt.encode({"iss": self._llave["client_email"], "scope": ALCANCE, "aud": self._llave["token_uri"],
                                   "iat": ahora, "exp": ahora + 3600}, self._llave["private_key"], algorithm="RS256")
            cuerpo = ("grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Ajwt-bearer&assertion=" + asercion).encode()
            req = urllib.request.Request(self._llave["token_uri"], data=cuerpo, method="POST",
                                         headers={"Content-Type": "application/x-www-form-urlencoded"})
            datos = self._pedir(req, "token")
            self._token, self._vence = datos["access_token"], ahora + int(datos.get("expires_in", 3600))
            return self._token

    def _pedir(self, req: urllib.request.Request, que: str) -> dict:
        try:
            with self._abrir(req, timeout=self._timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            # Solo el código y el inicio del mensaje de Google: nunca cabeceras ni el token
            detalle = e.read(300).decode("utf-8", "replace") if hasattr(e, "read") else ""
            raise ErrorVertex(f"Vertex {que}: HTTP {e.code} {detalle[:200]}") from e
        except (OSError, ValueError) as e:
            raise ErrorVertex(f"Vertex {que}: {type(e).__name__}") from e

    # ------------------------------------------------------------------ escaneo
    def buscar(self, lat: float, lng: float, radio_km: float, rubro: str, precio_referencia: float | None,
               contexto: dict) -> list[Competidor]:
        cuerpo = {
            "contents": [{"role": "user", "parts": [{"text": prompt_radar(rubro, radio_km)}]}],
            "tools": [{"googleMaps": {}}],
            "toolConfig": {"retrievalConfig": {"latLng": {"latitude": lat, "longitude": lng}, "languageCode": "es_PE"}},
            "generationConfig": {"temperature": 0.1},
        }
        req = urllib.request.Request(self._url, data=json.dumps(cuerpo).encode(), method="POST",
                                     headers={"Content-Type": "application/json",
                                              "Authorization": f"Bearer {self._token_vigente()}"})
        datos = self._pedir(req, "generateContent")
        cand = (datos.get("candidates") or [{}])[0]
        texto = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []))
        fuentes = [c.get("maps") or c.get("web") or {} for c in (cand.get("groundingMetadata") or {}).get("groundingChunks", [])]
        self.ultimas_fuentes = fuentes
        return a_competidores(extraer_json(texto), fuentes, lat, lng, radio_km, precio_referencia)


class FuenteConRespaldo:
    """Intenta Google Maps; si falla, usa el dataset semilla. `nombre` refleja la fuente que respondió la última vez,
    así el análisis queda marcado como maps_grounding o dataset_semilla y la web pone la etiqueta correcta."""

    def __init__(self, principal, respaldo) -> None:
        self._principal, self._respaldo = principal, respaldo
        self.nombre, self.modelo = principal.nombre, principal.modelo
        self.ultimo_error: str | None = None

    def buscar(self, *args, **kwargs) -> list[Competidor]:
        try:
            out = self._principal.buscar(*args, **kwargs)
            self.nombre, self.modelo, self.ultimo_error = self._principal.nombre, self._principal.modelo, None
            return out
        except FuenteNoDisponible as e:
            self.ultimo_error = str(e)[:250]
            log.warning("radar_maps_fallo_uso_semilla", extra={"error": self.ultimo_error})
            self.nombre, self.modelo = self._respaldo.nombre, self._respaldo.modelo
            return self._respaldo.buscar(*args, **kwargs)
