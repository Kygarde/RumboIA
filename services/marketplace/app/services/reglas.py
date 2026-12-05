"""Reglas de negocio del marketplace (RN-01, RN-02, RN-05). Funciones puras: se prueban sin BD."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

# Valores por defecto; los vigentes se leen de marketplace.reglas_negocio (versionados)
COMISION_PCT = Decimal("10")             # RN-01: 10% del monto del trabajo cerrado
MINIMO_SEMANAL = Decimal("20")           # RN-02: S/ 20 por semana de anuncio
MAX_PATROCINADOS = 2                     # RN-02: máximo 2 anuncios por pantalla
ETIQUETA = "Patrocinado"                 # RN-05: siempre etiquetado
ZONAS_AMPLIAS = {"Lima Norte", "Toda Lima"}   # un anuncio para la zona llega a todos sus distritos

CATEGORIAS = {"fotografia": "Fotografía", "diseno": "Diseño", "delivery": "Delivery", "empaques": "Empaques",
              "imprenta": "Imprenta", "otros": "Otros servicios"}

# Quién puede mover una solicitud y desde qué estado
TRANSICIONES = {
    "responder": ({"pendiente", "respondida"}, "respondida"),   # el aliado puede corregir su respuesta
    "aceptar": ({"respondida"}, "aceptada"),
    "cerrar": ({"aceptada"}, "cerrada"),
}


def dinero(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def comision(monto: Decimal, pct: Decimal = COMISION_PCT) -> Decimal:
    """RN-01: comisión = monto × % vigente, redondeada al céntimo."""
    return dinero(Decimal(monto) * Decimal(pct) / 100)


def minimo_anuncio(semanas: int, minimo_semanal: Decimal = MINIMO_SEMANAL) -> Decimal:
    """RN-02: presupuesto mínimo del paquete."""
    return dinero(minimo_semanal * semanas)


def errores_anuncio(titulo: str, categoria: str, distrito: str, semanas: int, presupuesto: Decimal,
                    minimo_semanal: Decimal = MINIMO_SEMANAL) -> list[dict[str, str]]:
    err = []
    if len(titulo.strip()) < 3:
        err.append({"campo": "titulo", "mensaje": "Escribe un título de al menos 3 caracteres"})
    if categoria not in CATEGORIAS:
        err.append({"campo": "categoria", "mensaje": "Elige una categoría"})
    if not distrito.strip():
        err.append({"campo": "distrito", "mensaje": "Elige el público"})
    if not 1 <= semanas <= 8:
        err.append({"campo": "semanas", "mensaje": "La duración va de 1 a 8 semanas"})
    elif presupuesto < minimo_anuncio(semanas, minimo_semanal):
        n = "semana" if semanas == 1 else "semanas"
        err.append({"campo": "presupuesto",
                    "mensaje": f"El mínimo es S/ {minimo_anuncio(semanas, minimo_semanal):.0f} para {semanas} {n} (S/ {minimo_semanal:.0f} por semana)"})
    return err


def errores_solicitud(detalle: str, fecha_deseada: date | None, presupuesto: Decimal | None, hoy: date) -> list[dict[str, str]]:
    err = []
    if not detalle.strip():
        err.append({"campo": "detalle", "mensaje": "Describe lo que necesitas"})     # HU-020 esc. 2
    if fecha_deseada and fecha_deseada < hoy:
        err.append({"campo": "fecha_deseada", "mensaje": "Elige una fecha desde hoy"})
    if presupuesto is not None and presupuesto < 0:
        err.append({"campo": "presupuesto", "mensaje": "El presupuesto no puede ser negativo"})
    return err


def vigencia(ahora: datetime, semanas: int) -> tuple[datetime, datetime]:
    """Al aprobarse, el anuncio corre desde ese momento por N semanas."""
    return ahora, ahora + timedelta(days=7 * semanas)


def llega_a(anuncio_distrito: str, distrito_cliente: str | None) -> bool:
    """¿El anuncio apunta a la zona del emprendedor?"""
    if anuncio_distrito in ZONAS_AMPLIAS:
        return True
    return bool(distrito_cliente) and anuncio_distrito.strip().lower() == distrito_cliente.strip().lower()


def elegir_patrocinados(candidatos: list, distrito_cliente: str | None, ahora: datetime, maximo: int = MAX_PATROCINADOS) -> list:
    """RN-02 y RN-05: solo anuncios activos y vigentes de la zona, de aliados activos, máximo 2.
    Rota con justicia: primero los que menos impresiones llevan (empate: el más antiguo)."""
    vigentes = [a for a in candidatos if a.estado == "activo" and a.inicia_at and a.termina_at
                and a.inicia_at <= ahora < a.termina_at and llega_a(a.distrito, distrito_cliente)]
    vigentes.sort(key=lambda a: (a.impresiones, a.inicia_at))
    elegidos, aliados = [], set()
    for a in vigentes:                   # un aliado no ocupa los 2 espacios
        if a.aliado_id not in aliados:
            elegidos.append(a)
            aliados.add(a.aliado_id)
        if len(elegidos) == maximo:
            break
    return elegidos


def mismo_mes(a: datetime, b: datetime) -> bool:
    return (a.year, a.month) == (b.year, b.month)
