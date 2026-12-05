"""GeminiProvider: la IA real de svc-inteligencia con la API de Gemini (Google AI Studio). ADR-013 revisada.

- Solo librería estándar (urllib): no agrega dependencias al contenedor.
- La API key llega por la variable de entorno GEMINI_API_KEY y viaja en la cabecera `x-goog-api-key`, nunca en la URL:
  así no aparece en logs, trazas ni mensajes de error. Además, cualquier error se limpia de la key antes de guardarse.
- Nivel gratuito: Google puede usar los prompts para mejorar sus productos. Por eso el contexto que se envía no lleva
  el nombre del negocio ni datos personales (RN-06). El resto (catálogo, precios, competencia ficticia) sí viaja.
- Las tareas que piden JSON usan salida estructurada; igual se valida con Pydantic y hay 1 reintento (reglas*.py)."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

from app.services.entidades import RespuestaIA

URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
TAREAS_JSON = {"diagnostico", "plan", "promociones"}
CAMPOS_PRIVADOS = {"negocio", "nombre", "nombre_negocio"}
REINTENTABLES = {429, 500, 503}


class ErrorGemini(Exception):
    """Falla de la API de Gemini (cuota, red, respuesta vacía). El servicio la registra en A-12."""


class GeminiProvider:
    def __init__(self, api_key: str, modelo: str, timeout_s: float = 60, reintentos: int = 2,
                 abrir=urllib.request.urlopen, dormir=time.sleep) -> None:
        if not api_key:
            raise ValueError("Falta GEMINI_API_KEY: define la variable de entorno de usuario (ver docs/guias/GEMINI_API.md)")
        self.modelo = modelo
        self._key, self._timeout, self._reintentos, self._abrir, self._dormir = api_key, timeout_s, reintentos, abrir, dormir

    @staticmethod
    def sin_nombre(prompt: str, contexto: dict) -> str:
        """Los prompts (services/prompts.py) llevan el contexto en JSON: se reemplaza el nombre del negocio."""
        for campo in CAMPOS_PRIVADOS:
            valor = contexto.get(campo)
            if isinstance(valor, str) and valor.strip():
                prompt = prompt.replace(json.dumps(valor, ensure_ascii=False), '"(omitido)"')
        return prompt

    def _limpio(self, texto: str) -> str:
        return texto.replace(self._key, "[API key oculta]")

    def generar(self, tipo: str, prompt: str, contexto: dict) -> RespuestaIA:
        prompt = self.sin_nombre(prompt, contexto)
        cuerpo: dict = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.4}}
        if tipo in TAREAS_JSON:
            cuerpo["generationConfig"]["responseMimeType"] = "application/json"
        try:
            datos = self._post(json.dumps(cuerpo).encode())
        except ErrorGemini as e:
            # Si la API ya no acepta el campo de salida JSON, se pide igual sin él: el prompt exige JSON y se valida después
            if "HTTP 400" not in str(e) or "responseMimeType" not in cuerpo["generationConfig"]:
                raise
            cuerpo["generationConfig"].pop("responseMimeType")
            datos = self._post(json.dumps(cuerpo).encode())
        try:
            partes = datos["candidates"][0]["content"]["parts"]
            texto = "".join(p.get("text", "") for p in partes).strip()
        except (KeyError, IndexError, TypeError) as e:
            motivo = (datos.get("promptFeedback") or {}).get("blockReason") or "sin candidatos"
            raise ErrorGemini(f"Gemini no devolvió texto ({motivo})") from e
        if not texto:
            raise ErrorGemini("Gemini devolvió una respuesta vacía")
        uso = datos.get("usageMetadata") or {}
        return RespuestaIA(texto=texto, modelo=datos.get("modelVersion") or self.modelo,
                           tokens_in=int(uso.get("promptTokenCount") or 0), tokens_out=int(uso.get("candidatesTokenCount") or 0))

    def _post(self, cuerpo: bytes) -> dict:
        req = urllib.request.Request(URL.format(modelo=self.modelo), data=cuerpo, method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": self._key})
        for intento in range(self._reintentos + 1):
            try:
                with self._abrir(req, timeout=self._timeout) as r:
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code in REINTENTABLES and intento < self._reintentos:
                    espera = e.headers.get("Retry-After") if e.headers else None
                    self._dormir(min(10.0, float(espera)) if espera and espera.isdigit() else 2.0 * (intento + 1))
                    continue
                detalle = ""
                try:
                    detalle = json.loads(e.read().decode("utf-8")).get("error", {}).get("message", "")[:160]
                except Exception:  # noqa: BLE001
                    pass
                raise ErrorGemini(self._limpio(f"HTTP {e.code}: {detalle or e.reason}")) from None
            except (urllib.error.URLError, TimeoutError) as e:
                if intento < self._reintentos:
                    self._dormir(2.0 * (intento + 1))
                    continue
                raise ErrorGemini(self._limpio(f"Sin conexión con Gemini: {getattr(e, 'reason', e)}")) from None
        raise ErrorGemini("Gemini no respondió")  # pragma: no cover
