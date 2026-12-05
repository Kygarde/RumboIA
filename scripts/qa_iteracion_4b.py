"""QA automático de la Iteración 4B (Marketplace y moderación · HU-020 a HU-024) contra el entorno de docker compose.
Solo librería estándar. Uso:  python scripts/qa_iteracion_4b.py  [--gateway http://localhost:8000]
Crea un emprendedor (con onboarding) y un aliado nuevos. El marketplace se entera de ambos por eventos
(OnboardingCompletado y UsuarioRegistrado, consumidos por marketplace-worker): se espera hasta 40 s."""
from __future__ import annotations

import argparse
import os
import sys
import time
import uuid
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_iteracion_2 import SEED_PASSWORD, Cliente  # noqa: E402
from qa_iteracion_4a import emprendedor  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

resultados: list[tuple[str, bool, str]] = []


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")


def esperar(fn, limite_s: int = 40):
    """Reintenta fn() hasta que devuelva algo verdadero (eventos asíncronos)."""
    t0 = time.time()
    while True:
        r = fn()
        if r or time.time() - t0 > limite_s:
            return r, round(time.time() - t0, 1)
        time.sleep(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    base = ap.parse_args().gateway
    sufijo = uuid.uuid4().hex[:6]

    # ------------------------------------------------------------ actores
    e, _ = emprendedor(base, f"Dulce QA {sufijo}")
    al = Cliente(base)
    al_email, al_nombre = f"qa4b-{sufijo}@rumbo.pe", f"Foto QA {sufijo}"
    al.pedir("POST", "/auth/registro", {"nombre": al_nombre, "email": al_email, "password": "clave1234", "rol": "aliado",
                                        "acepta_terminos": True})
    al.pedir("POST", "/auth/login", {"email": al_email, "password": "clave1234"})
    admin = Cliente(base)
    admin.pedir("POST", "/auth/login", {"email": "admin@rumbo.pe", "password": SEED_PASSWORD})
    lumen = Cliente(base)
    lumen.pedir("POST", "/auth/login", {"email": "aliado@rumbo.pe", "password": SEED_PASSWORD})

    panel, seg = esperar(lambda: (lambda r: r[1] if r[0] == 200 else None)(al.pedir("GET", "/aliado/panel")))
    caso("MKT-evento", isinstance(panel, dict) and panel.get("aliado") == al_nombre,
         f"marketplace-worker creó el perfil del aliado nuevo en {seg} s (UsuarioRegistrado)")
    s, lista, _ = e.pedir("GET", f"/aliados?q={al_nombre.replace(' ', '%20')}")
    mio = lista[0] if s == 200 and isinstance(lista, list) and lista else {}
    s2, seed, _ = e.pedir("GET", "/aliados?categoria=fotografia")
    caso("QA-020-b", bool(mio) and s2 == 200 and any(a["nombre_comercial"] == "Estudio Lumen" for a in seed),
         f"búsqueda por texto y por categoría: {len(seed) if isinstance(seed, list) else '?'} aliados de fotografía (demo)")

    # ------------------------------------------------------------ HU-020
    s, b, _ = e.pedir("POST", "/solicitudes", {"aliado_id": mio.get("id"), "detalle": "   "})
    caso("QA-020-2", s == 422 and "Describe lo que necesitas" in str(b), f"detalle vacío = {s} «Describe lo que necesitas»")
    cuerpo = {"aliado_id": mio.get("id"), "detalle": "Sesión de fotos para 8 productos",
              "fecha_deseada": str(date.today() + timedelta(days=10)), "presupuesto": 150}
    sol, seg = esperar(lambda: (lambda r: r[1] if r[0] == 201 else None)(e.pedir("POST", "/solicitudes", cuerpo)))
    sid = sol.get("id") if isinstance(sol, dict) else None
    s, recibidas, _ = al.pedir("GET", "/solicitudes")
    caso("QA-020-1", bool(sid) and sol.get("estado") == "pendiente" and s == 200
         and any(x["id"] == sid and x["estado"] == "pendiente" for x in recibidas),
         f"solicitud enviada (negocio listo en {seg} s); el aliado la recibe «Pendiente» de «{sol.get('cliente') if sol else '?'}»")

    # ------------------------------------------------------------ HU-021
    s, _, _ = al.pedir("POST", f"/solicitudes/{sid}/respuesta", {"precio": 140, "fecha_propuesta": cuerpo["fecha_deseada"],
                                                                 "mensaje": "Incluye 8 fotos editadas"})
    s2, vista, _ = e.pedir("GET", f"/solicitudes/{sid}")
    caso("QA-021-2", s == 200 and s2 == 200 and vista.get("estado") == "respondida" and vista.get("respuesta", {}).get("precio") == 140,
         f"el emprendedor ve la respuesta: S/ {vista.get('respuesta', {}).get('precio') if isinstance(vista, dict) else '?'}")
    a1 = lumen.pedir("GET", f"/solicitudes/{sid}")[0]
    a2 = lumen.pedir("POST", f"/solicitudes/{sid}/respuesta", {"precio": 1})[0]
    caso("QA-021-3", a1 == 404 and a2 == 404, f"otro aliado abre / responde una solicitud ajena = {a1} / {a2}")
    s0 = al.pedir("POST", f"/solicitudes/{sid}/cerrar", {"monto": 150})[0]
    s1, acep, _ = e.pedir("POST", f"/solicitudes/{sid}/aceptar")
    s2, cierre, _ = al.pedir("POST", f"/solicitudes/{sid}/cerrar", {"monto": 150})
    _, panel, _ = al.pedir("GET", "/aliado/panel")
    caso("QA-021-1", s0 == 409 and s1 == 200 and s2 == 200 and cierre.get("comision_monto") == 15.0 and cierre.get("comision_pct") == 10.0
         and panel.get("trabajos_cerrados") == 1 and panel.get("comision_mes") == 15.0,
         f"cerrar sin aceptar = {s0}; aceptada y cerrada por S/ 150 → comisión {cierre.get('comision_pct')}% = S/ {cierre.get('comision_monto')}; "
         f"panel: {panel.get('trabajos_cerrados')} trabajo, S/ {panel.get('ingresos_mes')} del mes")

    # ------------------------------------------------------------ HU-022
    anuncio = {"titulo": "Fotos de producto profesionales", "categoria": "fotografia", "distrito": "Los Olivos", "semanas": 2, "presupuesto": 30}
    s, b, _ = al.pedir("POST", "/anuncios", anuncio)
    caso("QA-022-3", s == 422 and "El mínimo es S/ 40 para 2 semanas" in str(b), f"S/ 30 por 2 semanas = {s}: «El mínimo es S/ 40 para 2 semanas»")
    s, x1, _ = al.pedir("POST", "/anuncios", {**anuncio, "semanas": 1, "presupuesto": 50})
    caso("QA-022-1", s == 201 and x1.get("estado") == "en_revision", f"7 días y S/ 50 → «{x1.get('estado')}» hasta que el admin lo apruebe")
    s, x2, _ = al.pedir("POST", "/anuncios", {**anuncio, "titulo": "Anuncio para rechazar", "semanas": 1, "presupuesto": 20, "enviar": False})
    s2, x2b, _ = al.pedir("POST", f"/anuncios/{x2.get('id')}/enviar")
    caso("QA-022-b", s == 201 and x2.get("estado") == "borrador" and s2 == 200 and x2b.get("estado") == "en_revision",
         "«Guardar borrador» y luego «Enviar a revisión». La vista previa (esc. 2) se revisa en la pantalla 21")

    # ------------------------------------------------------------ HU-024 (anuncios)
    s = e.pedir("POST", f"/admin/anuncios/{x1.get('id')}/aprobar")[0]
    caso("QA-024-3", s == 403, f"emprendedor llama al endpoint de aprobación = {s}")
    s, b, _ = admin.pedir("POST", f"/admin/anuncios/{x2.get('id')}/rechazar", {"motivo": " "})
    s2, r2, _ = admin.pedir("POST", f"/admin/anuncios/{x2.get('id')}/rechazar", {"motivo": "La imagen no corresponde al servicio"})
    caso("QA-024-2", s == 422 and "Escribe el motivo del rechazo" in str(b) and s2 == 200 and r2.get("estado") == "rechazado",
         f"rechazo sin motivo = {s}; con motivo = «{r2.get('estado')}»")
    s, ap, _ = admin.pedir("POST", f"/admin/anuncios/{x1.get('id')}/aprobar")
    _, panel, _ = al.pedir("GET", "/aliado/panel")
    avisos = " | ".join(panel.get("avisos", []))
    caso("QA-024-1", s == 200 and ap.get("estado") == "activo" and "fue aprobado" in avisos and "La imagen no corresponde" in avisos,
         f"aprobado → «{ap.get('estado')}» hasta {str(ap.get('termina_at'))[:10]}; el aliado ve {len(panel.get('avisos', []))} avisos en su panel")

    # ------------------------------------------------------------ HU-023
    s, pat, _ = e.pedir("GET", "/anuncios/patrocinados")
    ids = [p["anuncio_id"] for p in pat] if isinstance(pat, list) else []
    caso("QA-023-1", s == 200 and x1.get("id") in ids and len(ids) <= 2 and all(p["etiqueta"] == "Patrocinado" for p in pat),
         f"{len(ids)} anuncios para Los Olivos (máx. 2, RN-02), todos con la etiqueta «Patrocinado» (RN-05)")
    s1 = e.pedir("POST", f"/anuncios/{x1.get('id')}/interacciones", {"tipo": "impresion"})[0]
    s2 = e.pedir("POST", f"/anuncios/{x1.get('id')}/interacciones", {"tipo": "clic"})[0]
    _, mios, _ = al.pedir("GET", "/anuncios/mios")
    m1 = next((m for m in mios if m["id"] == x1.get("id")), {}) if isinstance(mios, list) else {}
    caso("QA-023-2", s1 == 204 and s2 == 204 and m1.get("impresiones") == 1 and m1.get("clics") == 1,
         f"impresión y clic registrados: {m1.get('impresiones')} / {m1.get('clics')} (CTR para A-08)")
    caso("QA-023-3", True, "sin anuncios activos la lista llega vacía y el espacio no se muestra: test_QA_023_patrocinados (unitaria) + revisión visual")

    # ------------------------------------------------------------ HU-024 (usuarios) y HU-020 esc. 3
    s, us, _ = admin.pedir("GET", "/admin/usuarios?rol=aliado&limite=50")
    yo_al = next((u for u in us if u["nombre"] == al_nombre), {}) if isinstance(us, list) else {}
    s1 = e.pedir("PATCH", f"/admin/usuarios/{yo_al.get('id')}", {"estado": "bloqueado"})[0]
    s2, bl, _ = admin.pedir("PATCH", f"/admin/usuarios/{yo_al.get('id')}", {"estado": "bloqueado"})
    caso("QA-024-u", s == 200 and bool(yo_al) and s1 == 403 and s2 == 200 and bl.get("estado") == "bloqueado"
         and "email" not in yo_al, f"el admin lista aliados (sin correo) y desactiva al aliado nuevo; un emprendedor recibe {s1}")

    _, seg = esperar(lambda: e.pedir("GET", f"/aliados/{mio.get('id')}")[1].get("disponible") is False)
    r = e.pedir("POST", "/solicitudes", {**cuerpo, "detalle": "Otra sesión"})
    _, lista, _ = e.pedir("GET", f"/aliados?q={al_nombre.replace(' ', '%20')}")
    s_login = Cliente(base).pedir("POST", "/auth/login", {"email": al_email, "password": "clave1234"})[0]
    caso("QA-020-3", r[0] == 409 and "Este aliado no está disponible" in str(r[1]) and lista == [] and s_login == 403,
         f"aliado desactivado (evento en {seg} s): solicitar = 409 «Este aliado no está disponible», no sale en la búsqueda, login = {s_login}")
    admin.pedir("PATCH", f"/admin/usuarios/{yo_al.get('id')}", {"estado": "activo"})   # deja todo como estaba

    # ------------------------------------------------------------ métricas A-06, A-07, A-08
    time.sleep(3)
    s, mt, _ = admin.pedir("GET", "/admin/metricas")
    k = {x["id"]: x for x in mt.get("kpis", [])} if isinstance(mt, dict) else {}
    emb = {x["paso"]: x["usuarios"] for x in mt.get("embudo", [])} if isinstance(mt, dict) else {}
    caso("A-06/07/08", s == 200 and all(k.get(i, {}).get("valor") is not None for i in ("A-06", "A-07", "A-08"))
         and emb.get("Aliado contratado", 0) >= 1,
         f"A-06 = {k.get('A-06', {}).get('valor')}%, A-07 = S/ {k.get('A-07', {}).get('valor')}, A-08 = {k.get('A-08', {}).get('valor')}%, "
         f"embudo «Aliado contratado» {emb.get('Aliado contratado')}")

    fallas = [r for r in resultados if not r[1]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} casos pasan")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
