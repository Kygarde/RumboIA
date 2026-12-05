from app import rutas
from app.limite import LimitadorVentana


def test_enrutamiento_por_prefijo():
    assert rutas.resolver("/auth/login") == "identidad"
    assert rutas.resolver("/admin/metricas.csv") == "telemetria"
    assert rutas.resolver("/admin/anuncios/abc/aprobar") == "marketplace"
    assert rutas.resolver("/aliado/panel") == "marketplace"
    assert rutas.resolver("/aliados") == "marketplace"
    assert rutas.resolver("/planes/x/megaprompt") == "inteligencia"
    assert rutas.resolver("/autorizar") is None and rutas.resolver("/") is None


def test_plantilla_oculta_uuids():
    r = "/planes/2b1e6c1a-1111-4222-8333-444455556666/aprobar"
    assert rutas.plantilla(r) == "/planes/{id}/aprobar"


def test_solo_registro_y_login_son_publicos():
    assert rutas.es_publica("POST", "/auth/login") and rutas.es_publica("post", "/auth/registro")
    assert not rutas.es_publica("GET", "/auth/me") and not rutas.es_publica("GET", "/auth/login")


def test_rutas_de_ia_se_excluyen_de_A09():
    assert rutas.es_ruta_ia("/planes/2b1e6c1a-1111-4222-8333-444455556666/regenerar")
    assert rutas.es_ruta_ia("/negocio/onboarding/completar")
    assert rutas.es_ruta_ia("/negocio/reanalizar")
    assert rutas.es_ruta_ia("/analisis/2b1e6c1a-1111-4222-8333-444455556666/ampliar")
    assert rutas.es_ruta_ia("/planes/2b1e6c1a-1111-4222-8333-444455556666/ajustar")
    assert rutas.es_ruta_ia("/planes")                      # POST /planes genera el plan con IA (Iteración 3C)
    assert not rutas.es_ruta_ia("/planes/actual")
    assert not rutas.es_ruta_ia("/planes/2b1e6c1a-1111-4222-8333-444455556666/aprobar")
    assert not rutas.es_ruta_ia("/planes/2b1e6c1a-1111-4222-8333-444455556666/inversion")
    assert not rutas.es_ruta_ia("/planes/2b1e6c1a-1111-4222-8333-444455556666/megaprompt")   # plantilla, sin IA (4A)
    assert rutas.resolver("/megaprompts") == "inteligencia" and rutas.resolver("/negocio/seguimiento") == "negocio"


def test_csrf_exige_cabecera_en_metodos_que_modifican():
    assert rutas.csrf_valido("GET", {})
    assert not rutas.csrf_valido("POST", {})
    assert rutas.csrf_valido("DELETE", {"x-requested-with": "rumbo-web"})


def test_rate_limit_ventana_deslizante():
    t = [0.0]
    lim = LimitadorVentana(maximo=3, ventana_s=60, reloj=lambda: t[0])
    assert all(lim.permitir("u")[0] for _ in range(3))
    ok, espera = lim.permitir("u")
    assert not ok and espera == 60
    assert lim.permitir("otro")[0]       # el límite es por usuario
    t[0] = 61
    assert lim.permitir("u")[0]


def test_borde_y_ip_del_cliente():
    assert rutas.borde_valido(None, "")
    assert not rutas.borde_valido(None, "x" * 32) and not rutas.borde_valido("falso", "x" * 32)
    assert rutas.borde_valido("x" * 32, "x" * 32)
    cab = {"x-forwarded-for": "1.1.1.1, 9.9.9.9", "x-rumbo-ip": "190.2.3.4"}
    assert rutas.ip_cliente(cab, "10.0.0.1", "") == "1.1.1.1"           # local: X-Forwarded-For de Next.js
    assert rutas.ip_cliente(cab, "10.0.0.1", "s") == "190.2.3.4"        # nube: la IP que puso Vercel
    assert rutas.ip_cliente({"x-forwarded-for": "6.6.6.6"}, None, "s") == "anon"


def test_limites_especiales():
    assert rutas.limite_especial("post", "/auth/registro") == "registro"
    assert rutas.limite_especial("POST", "/negocio/reanalizar") == "analisis"
    assert rutas.limite_especial("POST", "/negocio/onboarding/completar") == "analisis"
    assert rutas.limite_especial("GET", "/negocio") is None


def test_limitador_que_solo_cuenta_lo_creado():
    t = [0.0]
    lim = LimitadorVentana(2, 3600, reloj=lambda: t[0])
    assert lim.lleno("ip") == (False, 0)
    lim.anotar("ip")
    lim.anotar("ip")
    lleno, espera = lim.lleno("ip")
    assert lleno and espera == 3600
    t[0] = 3600
    assert lim.lleno("ip") == (False, 0)
