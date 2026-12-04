"""Megaprompt de 8 secciones (HU-017, estructura aprobada en 00_CONTEXTO_PROYECTO.md). Función pura y determinista.

Se arma con plantilla y no con la IA (ADR-022): usa solo datos guardados, no inventa cifras y permite garantizar que no
lleve datos personales (RN-06, Ley 29733). Ni el nombre del titular ni su correo llegan a svc-inteligencia; además
`sanitizar` borra correos y teléfonos que alguien haya escrito en un texto libre (nombre del negocio o de un producto)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal

from .entidades import Competidor, DiagnosticoP, Posicionamiento, VersionPlan

SECCIONES = ("perfil", "posicionamiento", "analisis_4p", "plan", "presupuesto")
IAS = {"generico": "Genérico", "chatgpt": "ChatGPT", "gemini": "Gemini", "claude": "Claude"}
TAREAS = {
    "calendario": ("Crear calendario de publicaciones",
                   "Crea un calendario de publicaciones de 4 semanas para mis redes, alineado al plan aprobado. "
                   "Para cada publicación indica día, red social, formato (post, historia o reel), idea y texto sugerido.",
                   "Una tabla por semana con las columnas Día, Red, Formato, Idea y Texto. Máximo 5 publicaciones por semana."),
    "copys": ("Escribir textos para anuncios",
              "Escribe 5 textos para anuncios pagados que apoyen las estrategias del plan. Cada uno con titular, "
              "texto de máximo 40 palabras y un llamado a la acción.",
              "Una lista numerada; cada anuncio con Titular, Texto y Llamado a la acción."),
    "plan_accion": ("Detallar el plan de acción",
                    "Convierte el cronograma en un plan de acción día por día: qué hacer, cuánto cuesta y cómo medir si funcionó.",
                    "Una tabla con las columnas Día, Acción, Costo (S/) e Indicador. Agrupa por semana."),
}
NOTA_IA = {
    "generico": "Si falta un dato, dilo y no lo inventes.",
    "chatgpt": "Si falta un dato, pregúntamelo antes de suponer.",
    "gemini": "No busques datos en internet: usa solo este documento.",
    "claude": "Antes de responder, revisa que cada número que uses aparezca en este documento.",
}
ANTIGUEDAD = {"menos_1_anio": "menos de 1 año", "1_a_3_anios": "de 1 a 3 años", "mas_3_anios": "más de 3 años"}
CANAL = {"instagram": "Instagram", "whatsapp": "WhatsApp", "ferias": "ferias", "tienda": "tienda física", "delivery": "apps de delivery"}
CUADRANTE = {"premium": "Premium (precio alto y calidad alta)", "valor": "Valor (precio bajo y calidad alta)",
             "economico": "Económico (precio bajo)", "riesgo": "Riesgo (precio alto sin respaldo de calidad)"}
P_NOMBRE = {"producto": "Producto", "precio": "Precio", "plaza": "Plaza", "promocion": "Promoción"}

_CORREO = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
_TELEFONO = re.compile(r"(\+?51[\s-]?)?\b9\d{2}[\s-]?\d{3}[\s-]?\d{3}\b")


def sanitizar(texto: str | None) -> str:
    """Borra correos y celulares peruanos de un texto libre (RN-06)."""
    t = _CORREO.sub("[dato omitido]", texto or "")
    return _TELEFONO.sub("[dato omitido]", t).strip()


def soles(v) -> str:
    d = Decimal(str(v or 0))
    return f"S/ {d:,.0f}" if d == d.to_integral() else f"S/ {d:,.2f}"


def _coma(v: float) -> str:
    return f"{v:g}".replace(".", ",")


@dataclass
class DatosMegaprompt:
    snapshot: dict
    radio_km: float
    posicionamiento: Posicionamiento | None
    competidores: list[Competidor]
    diagnostico: list[DiagnosticoP]
    version: VersionPlan
    capital: float
    presupuesto: float
    tope: Decimal
    secciones: list[str] = field(default_factory=list)


def tarea_de(codigo: str) -> tuple[str, str, str]:
    """(etiqueta, instrucción, formato). Una tarea escrita por el usuario se usa tal cual, sin datos personales."""
    if codigo in TAREAS:
        return TAREAS[codigo]
    libre = sanitizar(codigo)[:120]
    return libre, libre, "Usa títulos cortos, listas y tablas cuando ayuden a leer."


def construir(d: DatosMegaprompt, ia: str, secciones: list[str], tarea: str) -> str:
    s, v = d.snapshot, d.version
    _, instruccion, formato = tarea_de(tarea)
    rubro = "repostería" if s.get("rubro", "reposteria") == "reposteria" else s.get("rubro")
    distrito = s.get("distrito") or (s.get("zona") or {}).get("distrito_respaldo") or "Lima"
    out = ["# ROL",
           f"Actúa como estratega de marketing para microemprendedores de {rubro} en Lima, Perú. "
           "Responde en español neutro, claro y práctico, pensando en un negocio con poco presupuesto."]

    if "perfil" in secciones:
        canales = ", ".join(CANAL.get(c, c) for c in s.get("canales", [])) or "sin canales registrados"
        out += ["", "# CONTEXTO DEL NEGOCIO",
                f"- Negocio: {sanitizar(s.get('nombre')) or 'Mi negocio'} · {rubro} · {distrito}, Lima.",
                f"- Antigüedad: {ANTIGUEDAD.get(s.get('antiguedad'), 'no indicada')}. Vende por {canales}.",
                "- Catálogo:"]
        for p in s.get("productos", []):
            costo, precio = float(p["costo"]), float(p["precio"])
            margen = round((precio - costo) / precio * 100) if precio else 0
            out.append(f"  - {sanitizar(p['nombre'])}: {soles(precio)} (costo {soles(costo)}, margen {margen}%).")

    if "posicionamiento" in secciones and d.posicionamiento:
        pos = d.posicionamiento
        altas = [c for c in d.competidores if c.amenaza == "alta"]
        clave = sorted(d.competidores, key=lambda c: ({"alta": 0, "media": 1, "baja": 2}[c.amenaza], c.distancia_km))[:3]
        out += ["", "# POSICIONAMIENTO",
                f"- Cuadrante: {CUADRANTE[pos.cuadrante]}{' (referencial: pocos precios publicados)' if pos.es_referencial else ''}.",
                f"- {len(d.competidores)} competidores en {_coma(d.radio_km)} km; {len(altas)} de amenaza alta.",
                "- Competidores clave:"]
        for c in clave:
            precio = f"{soles(c.precio_promedio)} promedio" if c.precio_promedio is not None else "sin precio publicado"
            calif = f", {_coma(c.calificacion)} ★" if c.calificacion is not None else ""
            out.append(f"  - {c.nombre}: {precio}{calif}, a {_coma(round(c.distancia_km, 1))} km (amenaza {c.amenaza}).")
        out.append(f"- Lectura: {pos.lectura}")

    if "analisis_4p" in secciones and d.diagnostico:
        out += ["", "# ANÁLISIS 4P"]
        for x in d.diagnostico:
            hallazgos = "; ".join(f"{h.texto} ({h.evidencia})" for h in x.hallazgos)
            out.append(f"- {P_NOMBRE[x.p]} {x.puntaje}/10: {hallazgos}.")

    if "plan" in secciones:
        out += ["", "# PLAN APROBADO", f"- Objetivo: {v.objetivo}.", "- Estrategias:"]
        out += [f"  - {P_NOMBRE[e.p]}: {e.descripcion}." for e in v.estrategias]
        out.append("- Cronograma de 4 semanas:")
        for sem in range(1, 5):
            acciones = [a for a in v.acciones if a.semana == sem]
            if acciones:
                detalle = "; ".join(f"{a.descripcion}{f' ({soles(a.costo_estimado)})' if a.costo_estimado else ''}" for a in acciones)
                out.append(f"  - Semana {sem}: {detalle}.")

    if "presupuesto" in secciones and v.inversion:
        inv = v.inversion
        out += ["", "# PRESUPUESTO",
                f"- Capital disponible: {soles(d.capital)}. Presupuesto mensual declarado: {soles(d.presupuesto)}.",
                f"- Invertir {soles(inv.monto_total)} este mes ({_coma(float(inv.pct_capital))}% del capital). "
                f"Tope: {soles(d.tope)} (el menor entre el presupuesto y el 20% del capital).",
                "- Distribución por canal:"]
        out += [f"  - {canal}: {soles(monto)}." for canal, monto in inv.distribucion]
        out.append(f"- Retorno estimado (referencial): {soles(inv.retorno_min)} a {soles(inv.retorno_max)} en ventas adicionales.")

    limite = (f"- No propongas gastos que superen {soles(d.tope)} en el mes." if "presupuesto" in secciones
              else "- Prioriza acciones de bajo costo.")
    out += ["", "# TAREA", instruccion,
            "", "# RESTRICCIONES Y FORMATO DE SALIDA",
            "- Usa solo los datos de este documento.",
            limite,
            "- Tono cercano y profesional; español neutro, como para clientes de Lima.",
            f"- Formato: {formato}",
            "- Extensión: lo necesario para cumplir la tarea, sin introducciones largas.",
            f"- {NOTA_IA.get(ia, NOTA_IA['generico'])}"]
    return "\n".join(out) + "\n"


def palabras(texto: str) -> int:
    return len(re.findall(r"\S+", texto))
