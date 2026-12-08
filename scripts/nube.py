"""Despliegue de Rumbo en la nube (Iteración 6, ADR-025): Neon + Upstash + Render + Vercel.

Uso (lo llaman los .bat de la raíz; solo librería estándar + Docker):
  python scripts/nube.py preparar    llaves y contraseñas de la nube; roles y esquemas en Neon; prueba Upstash
  python scripts/nube.py render      carga los secretos en los 6 servicios de Render y los vuelve a desplegar
  python scripts/nube.py estado      último despliegue de cada servicio
  python scripts/nube.py despertar   despierta los 6 servicios (Render Free duerme tras 15 min) antes de la demo
  python scripts/nube.py qa          QA de humo contra la nube (iteraciones 2 y 5) a través de Vercel
  python scripts/nube.py diagnostico repite llamadas por Vercel y directo al gateway, y lee errores de Render
  python scripts/nube.py copiar_secreto copia el secreto del borde para pegarlo en Vercel (no lo muestra)
  python scripts/nube.py llave_gcp   guarda la llave de la cuenta de servicio de GCP (radar con Google Maps)
  python scripts/nube.py probar_radar 1 búsqueda real con Google Maps vía Vertex para comprobar la llave

Reglas de seguridad (GUIA_CONTINUIDAD):
- Los secretos se leen y se guardan SOLO en variables de entorno de usuario de Windows (HKCU\\Environment).
- Ningún valor secreto se imprime, se escribe en un archivo del repo ni viaja en una línea de comandos.
- Variables que pone el PO: NEON_DATABASE_URL, UPSTASH_REDIS_URL, RENDER_API_KEY, GEMINI_API_KEY y,
  después de crear el proyecto en Vercel, RUMBO_WEB_URL (no es secreta).
- Variables que crea `preparar` (una sola vez): RUMBO_NUBE_JWT_PRIVATE_KEY, RUMBO_NUBE_JWT_PUBLIC_KEY,
  RUMBO_NUBE_SEED_PASSWORD y RUMBO_NUBE_<SERVICIO>_DB_PASSWORD.
"""
from __future__ import annotations

import base64
import concurrent.futures
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICIOS_BD = ["identidad", "negocio", "inteligencia", "marketplace", "telemetria"]
SERVICIOS = ["gateway", *SERVICIOS_BD]
API_RENDER = "https://api.render.com/v1"
IMAGEN_PG = "postgres:16-alpine"
IMAGEN_REDIS = "redis:7-alpine"


class Falta(Exception):
    """Error para el PO: se muestra sin traza y sin valores secretos."""


# ----------------------------------------------------------------------------- variables de usuario
def leer(nombre: str) -> str | None:
    """Lee primero el registro de Windows (toma lo que el PO guardó aunque la terminal sea vieja)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            valor, _ = winreg.QueryValueEx(k, nombre)
            if valor:
                return str(valor).strip()
    except (ImportError, OSError):
        pass
    v = os.environ.get(nombre, "").strip()
    return v or None


def guardar(nombre: str, valor: str) -> None:
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, nombre, 0, winreg.REG_SZ, valor)
    except ImportError:  # fuera de Windows (pruebas): solo en este proceso
        pass
    os.environ[nombre] = valor


def requerir(*nombres: str) -> dict[str, str]:
    faltan = [n for n in nombres if not leer(n)]
    if faltan:
        raise Falta("Faltan variables de entorno de usuario: " + ", ".join(faltan)
                    + ". Créalas en Windows (Configuración > Variables de entorno) y vuelve a ejecutar.")
    return {n: leer(n) for n in nombres}  # type: ignore[misc]


# ----------------------------------------------------------------------------- secretos propios
def secretos_nube() -> dict[str, str]:
    """Genera una sola vez las llaves JWT y contraseñas de la nube; luego siempre devuelve las mismas."""
    nuevos = 0
    if not leer("RUMBO_NUBE_JWT_PRIVATE_KEY") or not leer("RUMBO_NUBE_JWT_PUBLIC_KEY"):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        priv = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
        pub = k.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
        guardar("RUMBO_NUBE_JWT_PRIVATE_KEY", base64.b64encode(priv).decode())
        guardar("RUMBO_NUBE_JWT_PUBLIC_KEY", base64.b64encode(pub).decode())
        nuevos += 2
    if not leer("RUMBO_NUBE_SECRETO_BORDE"):   # Vercel -> gateway -> servicios (ajuste de seguridad)
        guardar("RUMBO_NUBE_SECRETO_BORDE", secrets.token_urlsafe(32))
        nuevos += 1
    if not leer("RUMBO_NUBE_SEED_PASSWORD"):
        guardar("RUMBO_NUBE_SEED_PASSWORD", "Rumbo-" + secrets.token_urlsafe(12))
        nuevos += 1
    for svc in SERVICIOS_BD:
        n = f"RUMBO_NUBE_{svc.upper()}_DB_PASSWORD"
        if not leer(n):
            guardar(n, secrets.token_urlsafe(24))   # Neon pide al menos 60 bits de entropía
            nuevos += 1
    print(f"Secretos de la nube: {nuevos} nuevos, el resto ya existía (guardados en variables de usuario RUMBO_NUBE_*).")
    return {n: leer(n) for n in [
        "RUMBO_NUBE_JWT_PRIVATE_KEY", "RUMBO_NUBE_JWT_PUBLIC_KEY", "RUMBO_NUBE_SEED_PASSWORD", "RUMBO_NUBE_SECRETO_BORDE",
        *[f"RUMBO_NUBE_{s.upper()}_DB_PASSWORD" for s in SERVICIOS_BD]]}  # type: ignore[misc]


def url_servicio(neon_url: str, svc: str, password: str) -> str:
    """DATABASE_URL del rol del servicio, con el host y la base de la cadena de Neon del PO."""
    p = urllib.parse.urlsplit(neon_url)
    if p.scheme not in ("postgres", "postgresql") or not p.hostname:
        raise Falta("NEON_DATABASE_URL no parece una cadena de Neon (debe empezar con postgresql://).")
    if "-pooler" in p.hostname:
        raise Falta("NEON_DATABASE_URL usa el pooler. Copia en Neon la conexión directa (sin '-pooler' en el host).")
    base = p.path.lstrip("/") or "neondb"
    puerto = f":{p.port}" if p.port else ""
    usuario = f"{svc}_app:{urllib.parse.quote(password, safe='')}"
    return f"postgresql+psycopg://{usuario}@{p.hostname}{puerto}/{base}?sslmode=require"


def sql_roles(passwords: dict[str, str]) -> str:
    """Mismo modelo que infra/postgres/init (un rol y un esquema por servicio), idempotente para Neon."""
    partes = ["\\set ON_ERROR_STOP on", "CREATE EXTENSION IF NOT EXISTS citext;", "REVOKE CREATE ON SCHEMA public FROM PUBLIC;"]
    for svc in SERVICIOS_BD:
        pw = passwords[svc].replace("'", "''")
        partes.append(f"""
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{svc}_app') THEN CREATE ROLE {svc}_app LOGIN; END IF;
END $$;
ALTER ROLE {svc}_app WITH LOGIN PASSWORD '{pw}';
GRANT {svc}_app TO CURRENT_USER;
CREATE SCHEMA IF NOT EXISTS {svc} AUTHORIZATION {svc}_app;
REVOKE ALL ON SCHEMA {svc} FROM PUBLIC;
ALTER ROLE {svc}_app SET search_path = {svc}, public;""")
    partes.append("SELECT string_agg(nspname, ', ' ORDER BY nspname) AS esquemas_rumbo FROM pg_namespace "
                  "WHERE nspname IN ('identidad','negocio','inteligencia','marketplace','telemetria');")
    return "\n".join(partes) + "\n"


def docker(args: list[str], entrada: str | None = None, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """Los valores secretos viajan como variables de entorno del proceso (docker run -e NOMBRE), no en argv."""
    env = {**os.environ, **(env_extra or {})}
    try:
        return subprocess.run(["docker", *args], input=entrada, text=True, capture_output=True, env=env, timeout=300)
    except FileNotFoundError as e:
        raise Falta("No encuentro Docker. Abre Docker Desktop y vuelve a ejecutar.") from e


# ----------------------------------------------------------------------------- preparar
def preparar() -> None:
    v = requerir("NEON_DATABASE_URL", "UPSTASH_REDIS_URL")
    s = secretos_nube()
    passwords = {svc: s[f"RUMBO_NUBE_{svc.upper()}_DB_PASSWORD"] for svc in SERVICIOS_BD}
    for svc in SERVICIOS_BD:
        url_servicio(v["NEON_DATABASE_URL"], svc, passwords[svc])   # valida la cadena antes de tocar Neon

    print("Neon: creando roles y esquemas (un rol por servicio)...")
    r = docker(["run", "--rm", "-i", "-e", "PGURL", IMAGEN_PG, "sh", "-c", 'psql "$PGURL" -q -X -f -'],
               entrada=sql_roles(passwords), env_extra={"PGURL": v["NEON_DATABASE_URL"]})
    if r.returncode != 0:
        raise Falta("Neon rechazó la preparación: " + _sin_secretos(r.stderr, passwords.values(), v.values()))
    print("Neon listo. " + " ".join(r.stdout.split()))

    print("Neon: probando el acceso de cada rol a su esquema...")
    for svc in SERVICIOS_BD:
        url = url_servicio(v["NEON_DATABASE_URL"], svc, passwords[svc]).replace("postgresql+psycopg://", "postgresql://")
        r = docker(["run", "--rm", "-e", "PGURL", IMAGEN_PG, "sh", "-c",
                    'psql "$PGURL" -tA -X -c "SELECT current_user || \' -> \' || current_schema()"'],
                   env_extra={"PGURL": url})
        if r.returncode != 0:
            raise Falta(f"El rol {svc}_app no pudo conectarse: " + _sin_secretos(r.stderr, passwords.values(), v.values()))
        print("  " + r.stdout.strip())

    print("Upstash: probando Redis...")
    r = docker(["run", "--rm", "-e", "REDISCLI_URL", IMAGEN_REDIS, "sh", "-c", 'redis-cli -u "$REDISCLI_URL" PING'],
               env_extra={"REDISCLI_URL": v["UPSTASH_REDIS_URL"]})
    if "PONG" not in r.stdout:
        raise Falta("Upstash no respondió PONG. Revisa que UPSTASH_REDIS_URL empiece con rediss://. "
                    + _sin_secretos(r.stderr, v.values()))
    print("Upstash listo (PONG).")
    print("\nPreparación terminada. Siguiente paso: crear el Blueprint en Render y luego CONFIGURAR_RENDER.bat.")


def _sin_secretos(texto: str, *grupos) -> str:
    t = (texto or "").strip()
    for g in grupos:
        for valor in g:
            if valor:
                t = t.replace(valor, "***")
    return t[-400:]


# ----------------------------------------------------------------------------- Render
def _render(metodo: str, ruta: str, cuerpo: object | None = None) -> object:
    clave = leer("RENDER_API_KEY")
    req = urllib.request.Request(API_RENDER + ruta, method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    req.add_header("Authorization", f"Bearer {clave}")
    req.add_header("Accept", "application/json")
    if cuerpo is not None:
        req.add_header("Content-Type", "application/json")
    for intento in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                datos = r.read()
                return json.loads(datos) if datos else None
        except urllib.error.HTTPError as e:
            if e.code == 429 and intento < 3:
                time.sleep(5 * (intento + 1))
                continue
            if e.code == 401:
                raise Falta("Render rechazó RENDER_API_KEY (401). Crea otra en Account Settings > API Keys.") from e
            raise Falta(f"Render respondió {e.code} en {metodo} {ruta.split('/env-vars/')[0]}") from e
    raise Falta("Render no respondió")


def servicios_render() -> dict[str, dict]:
    encontrados: dict[str, dict] = {}
    for svc in SERVICIOS:
        lista = _render("GET", "/services?" + urllib.parse.urlencode({"name": f"rumbo-{svc}", "limit": 20})) or []
        for item in lista:  # type: ignore[union-attr]
            s = item.get("service", item)
            if s.get("name") == f"rumbo-{svc}":
                encontrados[svc] = {"id": s["id"], "url": (s.get("serviceDetails") or {}).get("url", "")}
    faltan = [f"rumbo-{s}" for s in SERVICIOS if s not in encontrados]
    if faltan:
        raise Falta("No encuentro en Render: " + ", ".join(faltan) + ". Crea primero el Blueprint con render.yaml.")
    return encontrados


def variables_por_servicio(svcs: dict[str, dict], v: dict[str, str], s: dict[str, str]) -> dict[str, dict[str, str]]:
    comun = {"REDIS_URL": v["UPSTASH_REDIS_URL"], "JWT_PUBLIC_KEY": s["RUMBO_NUBE_JWT_PUBLIC_KEY"],
             "RUMBO_SECRETO_BORDE": s["RUMBO_NUBE_SECRETO_BORDE"]}
    bd = {svc: {"DATABASE_URL": url_servicio(v["NEON_DATABASE_URL"], svc, s[f"RUMBO_NUBE_{svc.upper()}_DB_PASSWORD"])}
          for svc in SERVICIOS_BD}
    web = leer("RUMBO_WEB_URL") or ""
    salida = {svc: {**comun, **bd[svc]} for svc in SERVICIOS_BD}
    salida["identidad"].update({"JWT_PRIVATE_KEY": s["RUMBO_NUBE_JWT_PRIVATE_KEY"], "SEED_PASSWORD": s["RUMBO_NUBE_SEED_PASSWORD"]})
    salida["inteligencia"]["GEMINI_API_KEY"] = v["GEMINI_API_KEY"]
    llave_gcp, proyecto_gcp = leer("RUMBO_GCP_SA_JSON"), leer("RUMBO_GCP_PROYECTO")
    if llave_gcp and proyecto_gcp:   # ADR-027: radar con Google Maps vía Vertex (crédito de GCP del equipo)
        salida["inteligencia"].update({"RADAR_FUENTE": "maps", "GCP_PROYECTO": proyecto_gcp, "GCP_SA_JSON": llave_gcp})
        if leer("RUMBO_RADAR_MODELO"):   # el que eligió PROBAR_RADAR.bat
            salida["inteligencia"]["RADAR_MODELO"] = leer("RUMBO_RADAR_MODELO")
    salida["gateway"] = {**comun, **{f"{svc.upper()}_URL": svcs[svc]["url"] for svc in SERVICIOS_BD}}
    if web:
        salida["gateway"]["CORS_ORIGENES"] = web.rstrip("/")
    return salida


def render() -> None:
    v = requerir("NEON_DATABASE_URL", "UPSTASH_REDIS_URL", "RENDER_API_KEY", "GEMINI_API_KEY")
    s = secretos_nube()
    svcs = servicios_render()
    for svc, envs in variables_por_servicio(svcs, v, s).items():
        for clave, valor in envs.items():
            _render("PUT", f"/services/{svcs[svc]['id']}/env-vars/{clave}", {"value": valor})
        print(f"rumbo-{svc}: {len(envs)} variables cargadas ({', '.join(sorted(envs))})")
    for svc in SERVICIOS:
        _render("POST", f"/services/{svcs[svc]['id']}/deploys", {"clearCache": "do_not_clear"})
    print("\nDespliegue lanzado en los 6 servicios (tarda 5 a 10 min). Revisa con ESTADO_NUBE.bat.")
    print(f"URL del gateway (para Vercel, variable GATEWAY_URL): {svcs['gateway']['url']}")


def estado() -> None:
    requerir("RENDER_API_KEY")
    for svc, d in servicios_render().items():
        lista = _render("GET", f"/services/{d['id']}/deploys?limit=1") or []
        dep = (lista[0].get("deploy", lista[0]) if lista else {})  # type: ignore[index]
        print(f"rumbo-{svc:13s} {dep.get('status', 'sin despliegues'):24s} {d['url']}")


# ----------------------------------------------------------------------------- despertar y QA
def _salud(url: str) -> tuple[str, int, float]:
    t0 = time.time()
    try:
        with urllib.request.urlopen(url, timeout=150) as r:
            return url, r.status, time.time() - t0
    except urllib.error.HTTPError as e:
        return url, e.code, time.time() - t0
    except OSError:
        return url, 0, time.time() - t0


def despertar() -> None:
    requerir("RENDER_API_KEY")
    urls = [d["url"].rstrip("/") + "/health" for d in servicios_render().values()]
    web = leer("RUMBO_WEB_URL")
    if web:
        urls.append(web.rstrip("/") + "/login")
    print("Despertando (Render Free tarda hasta 1 min por servicio)...")
    with concurrent.futures.ThreadPoolExecutor(len(urls)) as ex:
        resultados = list(ex.map(_salud, urls))
    for url, st, seg in resultados:
        print(f"  {'OK ' if st == 200 else 'MAL'} {st:3d} {seg:5.1f} s  {url}")
    if any(st != 200 for _, st, _ in resultados):
        raise Falta("Algún servicio no respondió 200. Espera 1 minuto y vuelve a ejecutar.")
    print("Todo despierto. Tienes unos 15 minutos antes de que Render los vuelva a dormir.")


def qa() -> None:
    v = requerir("RUMBO_WEB_URL", "RENDER_API_KEY")
    s = secretos_nube()
    despertar()
    env = {**os.environ, "SEED_PASSWORD": s["RUMBO_NUBE_SEED_PASSWORD"]}
    web = v["RUMBO_WEB_URL"].rstrip("/")
    fallas = 0
    for script, extra in [("qa_iteracion_2.py", []), ("qa_iteracion_5.py", ["--web", web])]:
        print(f"\n=== {script} contra {web}")
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "scripts", script), "--gateway", web, *extra], env=env)
        fallas += r.returncode != 0
    fallas += qa_borde(web)
    if fallas:
        raise Falta(f"{fallas} script(s) o casos de QA con fallas en la nube.")


def _json(texto: str) -> dict:
    try:
        return json.loads(texto)
    except ValueError:
        return {}


def qa_borde(web: str) -> int:
    """Ajuste de seguridad: el borde cierra las URLs públicas de Render y el login despierta los servicios."""
    import http.cookiejar
    print(f"\n=== Borde y despertar contra {web}")
    svcs = servicios_render()
    jar = http.cookiejar.CookieJar()
    casos = []
    st, _, txt = _pedir(web, "GET", "/sistema/despertar", None, jar)
    casos.append(("QA-SEG-1", st == 200 and _json(txt).get("listo") is True, f"despertar desde la web = {st} {txt[:80]}"))
    st, _, txt = _pedir(svcs["gateway"]["url"], "GET", "/auth/me", None, jar)
    casos.append(("QA-SEG-2", st == 403 and _json(txt).get("codigo") == "GW-BORDE", f"gateway directo sin secreto = {st}"))
    try:
        with urllib.request.urlopen(svcs["identidad"]["url"].rstrip("/") + "/auth/me", timeout=90) as r:
            st, txt = r.status, r.read(300).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        st, txt = e.code, e.read(300).decode("utf-8", "replace")
    casos.append(("QA-SEG-3", st == 403 and _json(txt).get("codigo") == "SRV-BORDE", f"servicio identidad directo = {st}"))
    for cid, ok, detalle in casos:
        print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")
    malos = sum(not ok for _, ok, _ in casos)
    print(f"\n{len(casos) - malos}/{len(casos)} casos pasan")
    return malos


def _pedir(base: str, metodo: str, ruta: str, cuerpo: dict | None, jar) -> tuple[int, str, str]:
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    req = urllib.request.Request(base.rstrip("/") + "/api/v1" + ruta, method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    req.add_header("X-Requested-With", "rumbo-web")
    if cuerpo is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with op.open(req, timeout=60) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read(300).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), e.read(300).decode("utf-8", "replace")
    except OSError as e:
        return 0, "", f"sin respuesta: {type(e).__name__}"


def llave_gcp() -> None:
    """ADR-027: guarda la llave de la cuenta de servicio de GCP (rumbo-radar) como variable de usuario, en base64.
    Pide la ruta del archivo .json descargado; no muestra su contenido. Después hay que borrar el archivo."""
    ruta = input("Arrastra aquí el archivo .json de la llave y pulsa Enter: ").strip().strip('"')
    if not os.path.isfile(ruta):
        raise Falta("No encuentro ese archivo.")
    try:
        with open(ruta, encoding="utf-8") as f:
            llave = json.load(f)
    except (OSError, ValueError) as e:
        raise Falta("El archivo no es un JSON válido.") from e
    if llave.get("type") != "service_account" or not {"client_email", "private_key", "project_id"} <= set(llave):
        raise Falta("Ese archivo no es una llave de cuenta de servicio de Google Cloud.")
    guardar("RUMBO_GCP_SA_JSON", base64.b64encode(json.dumps(llave).encode()).decode())
    guardar("RUMBO_GCP_PROYECTO", llave["project_id"])
    print(f"Llave guardada (cuenta {llave['client_email']}, proyecto {llave['project_id']}).")
    print("BORRA AHORA el archivo .json (y vacía la papelera): la llave ya está en tu variable RUMBO_GCP_SA_JSON.")
    print("Siguiente paso: PROBAR_RADAR.bat")


# Modelos de Vertex a probar, del más nuevo al más antiguo. Un 404 (no existe o retirado) o un 400 (no admite la
# herramienta de Google Maps) no cuesta nada: se pasa al siguiente. Se queda el primero que responde.
MODELOS_RADAR = ("gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite",
                 "gemini-3-flash", "gemini-3-flash-preview", "gemini-2.5-flash")


def probar_radar() -> None:
    """Hace 1 búsqueda real con Google Maps (≈ US$ 0,025 del crédito) cerca de Plaza San Martín, Lima. Prueba los
    modelos de MODELOS_RADAR hasta encontrar uno disponible y lo guarda en RUMBO_RADAR_MODELO para Render."""
    v = requerir("RUMBO_GCP_SA_JSON", "RUMBO_GCP_PROYECTO")
    sys.path.insert(0, os.path.join(RAIZ, "services", "inteligencia"))
    from app.adapters.fuente_maps import FuenteMapsGrounding  # noqa: E402 - solo para esta prueba
    from app.services.puertos import FuenteNoDisponible  # noqa: E402
    elegido = leer("RUMBO_RADAR_MODELO")
    candidatos = ([elegido] if elegido else []) + [m for m in MODELOS_RADAR if m != elegido]
    cs, modelo, t0 = None, "", time.time()
    for modelo in candidatos:
        f = FuenteMapsGrounding(v["RUMBO_GCP_SA_JSON"], v["RUMBO_GCP_PROYECTO"], modelo=modelo)
        t0 = time.time()
        try:
            cs = f.buscar(-12.0517, -77.0347, 1.5, "reposteria", 40.0, {})
            break
        except FuenteNoDisponible as e:
            texto = str(e)
            if "HTTP 404" in texto or "HTTP 400" in texto:
                print(f"  {modelo}: no disponible para Google Maps en Vertex ({texto.split('{')[0].strip()})")
                continue
            raise Falta(f"Vertex no respondió bien con {modelo}: {texto}") from e
    if cs is None:
        raise Falta("Ningún modelo de la lista está disponible en Vertex con Google Maps. Avísale a Claude.")
    guardar("RUMBO_RADAR_MODELO", modelo)
    print(f"Modelo elegido: {modelo} (guardado en RUMBO_RADAR_MODELO).")
    print(f"Google Maps respondió en {time.time() - t0:.1f} s con {len(cs)} pastelerías a menos de 1,5 km.")
    directos = sum(1 for c in cs if c.fuente_ref and "/maps/search/" not in c.fuente_ref)
    for c in cs[:5]:
        print(f"  - {c.nombre} · {c.distancia_km} km · {c.calificacion or '-'} ★")
    print(f"Atribución: {directos} de {len(cs)} con el enlace exacto de Google Maps; el resto con una búsqueda en Google Maps.")
    print(f"Fuentes que devolvió Google ({len(f.ultimas_fuentes)}): "
          + ", ".join((x.get("title") or "?")[:40] for x in f.ultimas_fuentes[:8]))
    if not cs:
        raise Falta("La búsqueda no devolvió lugares válidos.")


def copiar_secreto() -> None:
    """Copia al portapapeles el secreto del borde para pegarlo en Vercel (RUMBO_SECRETO_BORDE). No lo imprime."""
    s = secretos_nube()
    try:
        subprocess.run(["clip"], input=s["RUMBO_NUBE_SECRETO_BORDE"], text=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        raise Falta("No pude usar el portapapeles de Windows (clip).") from e
    print("Secreto copiado al portapapeles. En Vercel: Settings > Environment Variables > Add:")
    print("  Key: RUMBO_SECRETO_BORDE   Value: Ctrl+V   Environments: Production, Preview y Development")
    print("Luego Deployments > los tres puntos del último > Redeploy.")


def diagnostico() -> None:
    """Repite por Vercel y directo al gateway las llamadas que fallaron en QA_NUBE y muestra Render logs de error."""
    import http.cookiejar
    v = requerir("RUMBO_WEB_URL", "RENDER_API_KEY")
    svcs = servicios_render()
    despertar()
    for nombre, base in [("Vercel", v["RUMBO_WEB_URL"]), ("gateway directo (con el borde activo debe dar 403)", svcs["gateway"]["url"])]:
        print(f"\n=== {nombre}")
        jar = http.cookiejar.CookieJar()
        email = f"diag-{secrets.token_hex(4)}@rumbo.pe"
        pasos = [("POST", "/auth/registro", {"nombre": "Diag QA", "email": email, "password": "clave1234",
                                            "rol": "emprendedor", "acepta_terminos": True}),
                 ("POST", "/auth/login", {"email": email, "password": "clave1234"}),
                 ("GET", "/negocio", None),
                 ("PUT", "/negocio", {"nombre": "Diag", "distrito": "Comas", "antiguedad": "menos_1_anio", "canales": ["instagram"]}),
                 ("GET", "/auth/me", None)]
        for metodo, ruta, cuerpo in pasos:
            st, tipo, texto = _pedir(base, metodo, ruta, cuerpo, jar)
            texto = texto.replace(email, "<correo>").replace("\n", " ")
            print(f"  {metodo:4s} {ruta:18s} {st:3d} {tipo[:28]:28s} {texto[:160]}")
    print("\n=== Últimos errores en Render (gateway, identidad, negocio)")
    for svc in ("gateway", "identidad", "negocio"):
        info = _render("GET", f"/services/{svcs[svc]['id']}")
        q = urllib.parse.urlencode({"ownerId": info["ownerId"], "resource": svcs[svc]["id"], "limit": 100,  # type: ignore[index]
                                    "direction": "backward"})
        try:
            datos = _render("GET", f"/logs?{q}") or {}
        except Falta as e:
            print(f"  rumbo-{svc}: no se pudieron leer los logs ({e})")
            continue
        lineas = [str(x.get("message", "")) for x in datos.get("logs", [])]  # type: ignore[union-attr]
        malas = [ln for ln in lineas if any(k in ln for k in ("ERROR", "Traceback", "Error", " 500 ", " 502 ", " 504 "))]
        print(f"  rumbo-{svc}: {len(malas)} líneas con error de las últimas {len(lineas)}")
        for ln in malas[:8]:
            print("    " + _sin_secretos(ln, [leer("UPSTASH_REDIS_URL") or "", leer("NEON_DATABASE_URL") or ""])[:300])


ACCIONES = {"preparar": preparar, "render": render, "estado": estado, "despertar": despertar, "qa": qa,
            "diagnostico": diagnostico, "copiar_secreto": copiar_secreto, "llave_gcp": llave_gcp,
            "probar_radar": probar_radar}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ACCIONES:
        print(__doc__)
        raise SystemExit(2)
    try:
        ACCIONES[sys.argv[1]]()
    except Falta as e:
        print(f"\nERROR: {e}")
        raise SystemExit(1) from None
