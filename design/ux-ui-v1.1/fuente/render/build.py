# -*- coding: utf-8 -*-
"""Renderiza 13_plan_estrategico (v1.1) y 26_exportar_plan_megaprompt a 1920x1080."""
import os, base64
from icons import svg
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;font-family:Inter,sans-serif;color:#1C1B29;background:#F7F6F2;overflow:hidden;
     -webkit-font-smoothing:antialiased;font-feature-settings:"tnum"}
.side{position:absolute;left:0;top:0;width:248px;height:1080px;background:#2D2A6E;color:#fff}
.logo{position:absolute;left:24px;top:30px;display:flex;align-items:center;gap:12px;font-weight:800;font-size:31px;letter-spacing:-.5px}
.menu{position:absolute;left:16px;top:110px;width:216px}
.mi{height:52px;margin-bottom:7px;border-radius:8px;display:flex;align-items:center;gap:16px;padding-left:14px;font-size:18px;font-weight:500;color:#fff}
.mi.act{background:#ECEBFA;color:#2D2A6E;font-weight:600}
.cfg{position:absolute;left:16px;top:912px;width:216px}
.div{position:absolute;left:16px;right:16px;top:970px;border-top:1px solid rgba(255,255,255,.18)}
.user{position:absolute;left:24px;top:990px;display:flex;align-items:center;gap:14px;font-size:19px;font-weight:500}
.av{width:42px;height:42px;border-radius:50%;background:#fff;color:#2D2A6E;font-weight:700;font-size:17px;display:flex;align-items:center;justify-content:center}
.top{position:absolute;left:248px;right:0;top:0;height:64px;background:#fff;border-bottom:1px solid #E4E2DA;display:flex;align-items:center;padding:0 32px}
.top h1{font-size:20px;font-weight:600}
.srch{position:absolute;left:1474px;top:12px;width:230px;height:40px;border:1px solid #E4E2DA;border-radius:8px;display:flex;align-items:center;padding-left:14px;color:#5E5C6E}
.bell{position:absolute;left:1724px;top:20px;color:#1C1B29}
.chip-plan{position:absolute;left:1768px;top:13px;height:38px;padding:0 16px;border-radius:999px;background:#ECEBFA;color:#5E5C6E;font-size:16px;display:flex;align-items:center}
.card{position:absolute;background:#fff;border:1px solid #E4E2DA;border-radius:14px;box-shadow:0 2px 8px rgba(28,27,41,.06)}
.btn2{height:52px;padding:0 24px;border:1.5px solid #2D2A6E;border-radius:8px;background:#fff;color:#2D2A6E;font-weight:600;font-size:18px;display:inline-flex;align-items:center;gap:10px}
.btn1{height:52px;padding:0 26px;border-radius:8px;background:#C2410C;color:#fff;font-weight:600;font-size:18px;display:inline-flex;align-items:center;gap:10px}
"""

MENU = [("home","Inicio"),("radar","Radar"),("chart","Posicionamiento"),("grid","Análisis 4P"),("file","Plan estratégico"),
        ("wallet","Inversión"),("tag","Promociones"),("users","Aliados"),("bars","Métricas")]

def shell(title, active, body):
    items = "".join(f'<div class="mi {"act" if n==active else ""}">{svg(i,22,"#2D2A6E" if n==active else "#fff")}{n}</div>' for i,n in MENU)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="side">
  <div class="logo">{svg("compass",34,"#E0562A",2)}Rumbo</div>
  <div class="menu">{items}</div>
  <div class="cfg"><div class="mi">{svg("gear",22,"#fff")}Configuración</div></div>
  <div class="div"></div>
  <div class="user"><div class="av">DM</div>Dulce Mía</div>
</div>
<div class="top"><h1>{title}</h1></div>
<div class="srch">{svg("search",17,"#5E5C6E")}</div>
<div class="bell">{svg("bell",22,"#1C1B29")}</div>
<div class="chip-plan">Plan Básico</div>
{body}
</body></html>"""

# ---------------------------------------------------------------- 26
MEGA = [
 ("h","# ROL"),
 ("t","Actúa como estratega de marketing para microemprendedores"),
 ("t","de repostería en Lima. Responde en español, claro y práctico."),
 ("s",""),
 ("h","# CONTEXTO DEL NEGOCIO"),
 ("t","Dulce Mía Repostería · Los Olivos, Lima · Gama media"),
 ("t","Vende desde hace menos de 1 año por Instagram y WhatsApp."),
 ("t","Catálogo: torta de chocolate S/ 65 (margen 42%), cheesecake"),
 ("t","de maracuyá S/ 55 (45%), alfajores x12 S/ 18 (50%)."),
 ("s",""),
 ("h","# POSICIONAMIENTO"),
 ("t","Cuadrante Valor → Premium. 14 competidores en 2 km;"),
 ("t","amenaza alta: Pastelería La Abuela (S/ 70 prom., 4.6★)."),
 ("s",""),
 ("h","# ANÁLISIS 4P"),
 ("t","Producto 7/10 · Precio 6/10 · Plaza 5/10 · Promoción 4/10"),
 ("s",""),
 ("h","# PLAN APROBADO"),
 ("t","Objetivo: 40 pedidos en 30 días. Combo navideño S/ 85,"),
 ("t","destacar cheesecake de maracuyá, delivery en 3 km."),
 ("s",""),
 ("h","# PRESUPUESTO"),
 ("t","Invertir S/ 280 este mes (19% del capital disponible)."),
 ("s",""),
 ("h","# TAREA"),
 ("t","Crea un calendario de publicaciones de 4 semanas..."),
]

def chip(txt, act=False):
    st = "background:#2D2A6E;color:#fff;border-color:#2D2A6E" if act else "background:#fff;color:#1C1B29"
    return f'<div style="height:44px;padding:0 20px;border:1px solid #E4E2DA;border-radius:999px;display:inline-flex;align-items:center;font-size:16px;font-weight:500;{st}">{txt}</div>'

def check(txt):
    return f'''<div style="display:flex;align-items:center;gap:14px;height:46px;border-bottom:1px solid #F0EEE8;font-size:17px">
      <div style="width:22px;height:22px;border-radius:5px;background:#2D2A6E;display:flex;align-items:center;justify-content:center">{svg("check",15,"#fff",3)}</div>{txt}</div>'''

def build26():
    lines = []
    for k, t in MEGA:
        if k == "h": lines.append(f'<div style="color:#F08A5D;font-weight:700">{t}</div>')
        elif k == "s": lines.append('<div style="height:12px"></div>')
        else: lines.append(f'<div style="color:#E7E5F0">{t}</div>')
    lab = 'font-size:15px;font-weight:600;color:#5E5C6E;text-transform:uppercase;letter-spacing:.6px;margin-bottom:14px'
    body = f"""
<div class="card" style="left:281px;top:96px;width:1607px;height:120px;padding:0 32px;display:flex;align-items:center;justify-content:space-between">
  <div>
    <div style="font-size:40px;font-weight:700;letter-spacing:-.6px">Exportar como megaprompt</div>
    <div style="font-size:18px;color:#5E5C6E;margin-top:8px">Lleva tu plan a cualquier IA para crear contenido, anuncios o un plan de acción detallado</div>
  </div>
  <div style="height:38px;padding:0 16px;border-radius:999px;background:#E3F3EE;color:#17705B;font-size:16px;font-weight:600;display:flex;align-items:center;gap:8px">{svg("badge",18,"#17705B",1.8)}Plan aprobado</div>
</div>

<div class="card" style="left:281px;top:240px;width:520px;height:712px;padding:28px 28px">
  <div style="{lab}">IA de destino</div>
  <div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:28px">{chip("Genérico",True)}{chip("ChatGPT")}{chip("Gemini")}{chip("Claude")}</div>
  <div style="{lab}">Secciones a incluir</div>
  <div style="margin-bottom:26px">{check("Perfil del negocio")}{check("Posicionamiento")}{check("Análisis 4P")}{check("Plan y cronograma")}{check("Presupuesto")}</div>
  <div style="{lab}">¿Qué le pedirás a la IA?</div>
  <div style="height:52px;border:1px solid #E4E2DA;border-radius:8px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;font-size:17px;margin-bottom:24px">Crear calendario de publicaciones{svg("chev",20,"#5E5C6E")}</div>
  <div style="background:#ECEBFA;border-radius:10px;padding:14px 16px;display:flex;gap:12px;align-items:flex-start;font-size:15px;color:#2D2A6E;line-height:1.45">
    <div style="flex:none;margin-top:1px">{svg("lock",20,"#2D2A6E")}</div>No incluimos datos personales ni de contacto en el megaprompt.</div>
</div>

<div class="card" style="left:825px;top:240px;width:1063px;height:712px;background:#1C1B29;border-color:#1C1B29;padding:24px 32px;overflow:hidden">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px">
    <div style="display:flex;align-items:center;gap:10px;color:#fff;font-size:20px;font-weight:600">{svg("sparkles",20,"#F08A5D")}Vista previa</div>
    <div style="height:32px;padding:0 14px;border-radius:999px;background:rgba(255,255,255,.1);color:#C9C7D6;font-size:15px;display:flex;align-items:center">1,240 palabras</div>
  </div>
  <div style="border-top:1px solid rgba(255,255,255,.1);padding-top:20px;font-family:'DejaVu Sans Mono',monospace;font-size:16.5px;line-height:1.55">{''.join(lines)}</div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:140px;background:linear-gradient(rgba(28,27,41,0),#1C1B29)"></div>
</div>

<div style="position:absolute;left:248px;right:0;top:976px;height:104px;background:#fff;border-top:1px solid #E4E2DA;display:flex;align-items:center;justify-content:space-between;padding:0 32px">
  <div style="display:flex;align-items:center;gap:10px;color:#2D2A6E;font-size:18px;font-weight:600;text-decoration:underline;text-underline-offset:4px">{svg("history",20,"#2D2A6E")}Ver exportaciones anteriores</div>
  <div style="display:flex;gap:16px">
    <div class="btn2">{svg("copy",20,"#2D2A6E")}Copiar al portapapeles</div>
    <div class="btn2">{svg("download",20,"#2D2A6E")}Descargar .md</div>
    <div class="btn1">{svg("sparkles",20,"#fff")}Generar megaprompt</div>
  </div>
</div>"""
    return shell("Exportar megaprompt", "Plan estratégico", body)

# ---------------------------------------------------------------- 13 (edición)
def build13():
    img = base64.b64encode(open(os.path.join(HERE, "base13.png"), "rb").read()).decode()
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
body{{background:url(data:image/png;base64,{img}) no-repeat 0 0/1920px 1080px}}</style></head><body>
<div class="btn2" style="position:absolute;right:{1920-1596}px;top:124px;height:48px;padding:0 20px;font-size:17px">{svg("share",19,"#2D2A6E")}Exportar megaprompt</div>
</body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    for name, html in [("26_exportar_plan_megaprompt", build26()), ("13_plan_estrategico", build13())]:
        f = os.path.join(OUT, name + ".html"); open(f, "w", encoding="utf-8").write(html)
        pg.goto("file://" + f); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(OUT, name + ".png"))
        print("ok", name)
    b.close()
