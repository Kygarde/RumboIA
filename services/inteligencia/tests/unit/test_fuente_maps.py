"""ADR-027: radar con Google Maps (Vertex). Sin red: la llave se genera en la prueba y las respuestas son falsas."""
import base64
import io
import json
import urllib.error

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.adapters.fuente_maps import (FuenteConRespaldo, FuenteMapsGrounding, a_competidores, enlace_de, extraer_json,
                                      leer_llave, prompt_radar)
from app.adapters.fuente_semilla import DatasetSemilla
from app.core.config import Config
from app.core.proveedor_ia import crear_fuente
from app.services.puertos import FuenteNoDisponible

LAT, LNG = -12.0, -77.05


def _llave() -> str:
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    return json.dumps({"client_email": "radar@rumbo-radar.iam.gserviceaccount.com", "private_key": pem,
                       "token_uri": "https://oauth2.googleapis.com/token"})


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _respuesta_vertex(items, chunks):
    return {"candidates": [{"content": {"parts": [{"text": "```json\n" + json.dumps(items) + "\n```"}]},
                            "groundingMetadata": {"groundingChunks": [{"maps": c} for c in chunks]}}]}


def _abridor(vertex: dict, llamadas: list):
    def abrir(req, timeout):
        llamadas.append(req)
        if "oauth2" in req.full_url:
            return Resp(json.dumps({"access_token": "tok-123", "expires_in": 3600}).encode())
        return Resp(json.dumps(vertex).encode())
    return abrir


ITEMS = [
    {"nombre": "Pastelería Real", "lat": -12.003, "lng": -77.05, "calificacion": 4.6, "num_resenas": 210, "nivel_precio": 2},
    {"nombre": "Lejos SAC", "lat": -12.2, "lng": -77.05, "calificacion": 4.0, "num_resenas": 5, "nivel_precio": 1},
    {"nombre": "Sin coordenadas", "calificacion": 4.1},
    {"nombre": "Pastelería Real", "lat": -12.003, "lng": -77.05},
]
CHUNKS = [{"title": "Pastelería Real", "uri": "https://maps.google.com/?cid=1", "placeId": "places/abc"}]


def test_llave_en_json_o_base64_y_validada():
    crudo = _llave()
    assert leer_llave(crudo)["client_email"].endswith("iam.gserviceaccount.com")
    assert leer_llave(base64.b64encode(crudo.encode()).decode())["token_uri"]
    with pytest.raises(ValueError, match="cuenta de servicio"):
        leer_llave('{"type": "otro"}')


def test_valida_radio_coordenadas_duplicados_y_atribucion():
    cs = a_competidores(ITEMS, CHUNKS, LAT, LNG, 1.0, 40.0)
    assert [c.nombre for c in cs] == ["Pastelería Real"]
    c = cs[0]
    assert c.fuente_ref == "https://maps.google.com/?cid=1" and c.distancia_km == pytest.approx(0.33, abs=0.01)
    assert c.precio_promedio == 40 and c.calificacion == 4.6 and c.num_resenas == 210


def test_enlace_por_titulo_parecido_o_busqueda_de_maps():
    fuentes = [{"title": "Dulce Alpaca - Pastelería", "uri": "https://maps.google.com/?cid=9"}]
    assert enlace_de("Dulce Alpaca", fuentes, LAT, LNG) == "https://maps.google.com/?cid=9"
    otro = enlace_de("Café Libertador", fuentes, LAT, LNG)
    assert otro.startswith("https://www.google.com/maps/search/?api=1&query=") and "Libertador" in otro


def test_extraer_json_tolera_texto_alrededor_y_falla_claro():
    assert extraer_json('Aquí tienes:\n[{"nombre": "A"}]\nListo') == [{"nombre": "A"}]
    with pytest.raises(FuenteNoDisponible):
        extraer_json("no encontré nada")


def test_buscar_pide_token_y_usa_maps_con_la_ubicacion():
    llamadas: list = []
    f = FuenteMapsGrounding(_llave(), "rumbo-radar", abrir=_abridor(_respuesta_vertex(ITEMS, CHUNKS), llamadas))
    cs = f.buscar(LAT, LNG, 1.0, "reposteria", 40.0, {})
    assert len(cs) == 1 and len(llamadas) == 2
    cuerpo = json.loads(llamadas[1].data)
    assert cuerpo["tools"] == [{"googleMaps": {}}]
    assert cuerpo["toolConfig"]["retrievalConfig"]["latLng"] == {"latitude": LAT, "longitude": LNG}
    assert llamadas[1].get_header("Authorization") == "Bearer tok-123"
    assert "projects/rumbo-radar/locations/global" in llamadas[1].full_url
    f.buscar(LAT, LNG, 1.0, "reposteria", 40.0, {})        # el token se reutiliza
    assert sum("oauth2" in r.full_url for r in llamadas) == 1
    assert "pastelerías" in prompt_radar("reposteria", 2)


def test_respaldo_usa_el_dataset_si_vertex_falla():
    def abrir(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 403, "denied", {}, io.BytesIO(b'{"error": "PERMISSION_DENIED"}'))

    f = FuenteConRespaldo(FuenteMapsGrounding(_llave(), "rumbo-radar", abrir=abrir), DatasetSemilla())
    cs = f.buscar(LAT, LNG, 2.0, "reposteria", 40.0, {"intento": 1, "nombre": ""})
    assert cs and f.nombre == "dataset_semilla" and "403" in (f.ultimo_error or "")
    assert "Bearer" not in (f.ultimo_error or "")


def test_config_elige_la_fuente():
    base = {"jwt_public_key": "x", "ia_demora_etapa_s": 0}
    assert isinstance(crear_fuente(Config(**base)), DatasetSemilla)
    f = crear_fuente(Config(**base, radar_fuente="maps", gcp_proyecto="rumbo-radar", gcp_sa_json=_llave()))
    assert isinstance(f, FuenteConRespaldo) and f.nombre == "maps_grounding"
    with pytest.raises(RuntimeError):
        crear_fuente(Config(**base, radar_fuente="otra"))
    with pytest.raises(ValueError, match="GCP_SA_JSON"):
        crear_fuente(Config(**base, radar_fuente="maps", gcp_proyecto="rumbo-radar"))
