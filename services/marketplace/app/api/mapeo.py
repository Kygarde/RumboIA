"""Entidades → DTO (compartido por los routers)."""
from app.schemas.marketplace import AliadoOut, AnuncioOut, RespuestaOut, SolicitudOut
from app.services.entidades import Aliado, Anuncio, Solicitud


def _f(x):
    return float(x) if x is not None else None


def aliado_out(a: Aliado, patrocinado: bool = False) -> AliadoOut:
    return AliadoOut(id=a.id, nombre_comercial=a.nombre_comercial, categoria=a.categoria, distrito=a.distrito,
                     calificacion=_f(a.calificacion), precio_desde=_f(a.precio_desde), patrocinado=patrocinado,
                     disponible=a.activo, descripcion=a.descripcion)


def solicitud_out(s: Solicitud) -> SolicitudOut:
    r = s.respuesta
    return SolicitudOut(id=s.id, aliado_id=s.aliado_id, aliado=s.aliado_nombre or "", cliente=s.cliente_nombre or "Emprendedor",
                        detalle=s.detalle, estado=s.estado, fecha_deseada=s.fecha_deseada, presupuesto=_f(s.presupuesto),
                        respuesta=RespuestaOut(precio=float(r.precio), fecha_propuesta=r.fecha_propuesta, mensaje=r.mensaje) if r else None,
                        monto_cerrado=_f(s.monto_cerrado), created_at=s.created_at)


def anuncio_out(x: Anuncio) -> AnuncioOut:
    return AnuncioOut(id=x.id, titulo=x.titulo, categoria=x.categoria, distrito=x.distrito, semanas=x.semanas,
                      presupuesto=float(x.presupuesto), estado=x.estado, motivo_rechazo=x.motivo_rechazo, impresiones=x.impresiones,
                      clics=x.clics, inicia_at=x.inicia_at, termina_at=x.termina_at, aliado=x.aliado_nombre, created_at=x.created_at)
