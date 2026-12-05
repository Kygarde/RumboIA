"""GeminiProvider sin red: se reemplaza urlopen por un doble. Verifica cabecera, privacidad, reintentos y errores."""
import io
import json
import urllib.error

import pytest

from app.adapters.ia_gemini import ErrorGemini, GeminiProvider
from app.services import prompts

KEY = "AIza-clave-de-prueba-123"


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def ok(texto="hola", modelo="gemini-x"):
    return Resp(json.dumps({"candidates": [{"content": {"parts": [{"text": texto}]}}], "modelVersion": modelo,
                            "usageMetadata": {"promptTokenCount": 120, "candidatesTokenCount": 40}}).encode())


def http(code, msg="error"):
    return urllib.error.HTTPError("https://x", code, msg, {}, io.BytesIO(json.dumps({"error": {"message": msg}}).encode()))


class Red:
    def __init__(self, *respuestas):
        self.respuestas, self.pedidos, self.esperas = list(respuestas), [], []

    def __call__(self, req, timeout):
        self.pedidos.append(req)
        r = self.respuestas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def proveedor(red):
    return GeminiProvider(KEY, "gemini-3.5-flash-lite", abrir=red, dormir=red.esperas.append)


def test_llamada_normal_key_en_cabecera_y_no_en_url():
    red = Red(ok('{"a": 1}'))
    r = proveedor(red).generar("plan", "prompt", {})
    req = red.pedidos[0]
    assert r.texto == '{"a": 1}' and r.tokens_in == 120 and r.tokens_out == 40 and r.modelo == "gemini-x"
    assert req.get_header("X-goog-api-key") == KEY and KEY not in req.full_url
    assert req.full_url.endswith("/models/gemini-3.5-flash-lite:generateContent")
    assert json.loads(req.data)["generationConfig"]["responseMimeType"] == "application/json"


def test_texto_libre_no_pide_json():
    red = Red(ok())
    proveedor(red).generar("posicionamiento", "p", {})
    assert "responseMimeType" not in json.loads(red.pedidos[0].data)["generationConfig"]


def test_no_envia_el_nombre_del_negocio():
    ctx = {"negocio": "Dulce Mía de Rosa Quispe", "distrito": "Los Olivos", "precio_promedio_propio": 46}
    red = Red(ok())
    proveedor(red).generar("posicionamiento", prompts.posicionamiento(ctx), ctx)
    enviado = json.loads(red.pedidos[0].data)["contents"][0]["parts"][0]["text"]
    assert "Rosa" not in enviado and "Dulce" not in enviado and "Los Olivos" in enviado and '"(omitido)"' in enviado


def test_reintenta_ante_cuota_y_luego_responde():
    red = Red(http(429, "Resource exhausted"), http(503), ok())
    assert proveedor(red).generar("plan", "p", {}).texto == "hola"
    assert red.esperas == [2.0, 4.0]


def test_cuota_agotada_da_error_sin_la_key():
    red = Red(http(429, f"Quota exceeded for key {KEY}"), http(429), http(429))
    with pytest.raises(ErrorGemini) as e:
        proveedor(red).generar("plan", "p", {})
    assert "HTTP 429" in str(e.value) and KEY not in str(e.value)


def test_key_invalida_no_reintenta():
    red = Red(http(400, "API key not valid"))
    with pytest.raises(ErrorGemini):
        proveedor(red).generar("posicionamiento", "p", {})
    assert len(red.pedidos) == 1


def test_si_rechaza_el_campo_json_reintenta_sin_el():
    red = Red(http(400, "Invalid JSON payload received. Unknown name responseMimeType"), ok("{}"))
    assert proveedor(red).generar("diagnostico", "p", {}).texto == "{}"
    assert "responseMimeType" not in json.loads(red.pedidos[1].data)["generationConfig"]


def test_respuesta_bloqueada_o_vacia():
    for cuerpo in ({"promptFeedback": {"blockReason": "SAFETY"}}, {"candidates": [{"content": {"parts": [{"text": " "}]}}]}):
        with pytest.raises(ErrorGemini):
            proveedor(Red(Resp(json.dumps(cuerpo).encode()))).generar("plan", "p", {})


def test_sin_key_no_arranca():
    with pytest.raises(ValueError):
        GeminiProvider("", "gemini-3.5-flash-lite")


def test_sin_red():
    red = Red(urllib.error.URLError("timeout"), urllib.error.URLError("timeout"), urllib.error.URLError("timeout"))
    with pytest.raises(ErrorGemini) as e:
        proveedor(red).generar("plan", "p", {})
    assert "Sin conexión" in str(e.value)
