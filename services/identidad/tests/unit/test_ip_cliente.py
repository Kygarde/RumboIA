from app.api.auth import ip_cliente


def test_toma_la_primera_ip_de_x_forwarded_for():
    assert ip_cliente("190.43.1.7, 10.0.0.2", "10.0.0.2") == "190.43.1.7"


def test_valores_que_no_son_ip_no_llegan_a_la_bd():
    assert ip_cliente(None, "testclient") is None          # TestClient de Starlette
    assert ip_cliente("<script>", "127.0.0.1") == "127.0.0.1"
    assert ip_cliente("", None) is None
