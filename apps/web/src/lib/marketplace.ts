// Marketplace (Iteración 4B): tipos del contrato y reglas que la pantalla muestra en vivo.
// Mismas reglas que el backend (services/marketplace/app/services/reglas.py): RN-01, RN-02 y RN-05.
import type { NombreIcono } from "@/components/ui/Icono";

export type Aliado = { id: string; nombre_comercial: string; categoria: string; distrito: string; calificacion: number | null;
  precio_desde: number | null; patrocinado: boolean; disponible: boolean; descripcion: string | null };
export type EstadoSolicitud = "pendiente" | "respondida" | "aceptada" | "rechazada" | "cerrada" | "cancelada";
export type Solicitud = { id: string; aliado_id: string; aliado: string; cliente: string; detalle: string; estado: EstadoSolicitud;
  fecha_deseada: string | null; presupuesto: number | null; created_at: string; monto_cerrado: number | null;
  respuesta: { precio: number; fecha_propuesta: string | null; mensaje: string | null } | null };
export type EstadoAnuncio = "borrador" | "en_revision" | "activo" | "rechazado" | "finalizado";
export type Anuncio = { id: string; titulo: string; categoria: string; distrito: string; semanas: number; presupuesto: number;
  estado: EstadoAnuncio; motivo_rechazo: string | null; impresiones: number; clics: number; inicia_at: string | null;
  termina_at: string | null; aliado: string | null; created_at: string | null };
export type Patrocinado = { anuncio_id: string; aliado: Aliado; titulo: string; etiqueta: "Patrocinado" };
export type Panel = { aliado: string; solicitudes_nuevas: number; trabajos_cerrados: number; ingresos_mes: number; comision_mes: number;
  anuncio_activo: Anuncio | null; avisos: string[] };
export type Cierre = { trabajo_id: string; monto: number; comision_pct: number; comision_monto: number };

export const COMISION_PCT = 10;        // RN-01 (el backend usa el % vigente de reglas_negocio)
export const MINIMO_SEMANAL = 20;      // RN-02
export const ETIQUETA = "Patrocinado"; // RN-05

export const CATEGORIAS: [string, string, NombreIcono][] = [
  ["fotografia", "Fotografía", "camara"], ["diseno", "Diseño", "chispa"], ["delivery", "Delivery", "camion"],
  ["empaques", "Empaques", "caja"], ["imprenta", "Imprenta", "documento"], ["otros", "Otros servicios", "tienda"],
];
export const nombreCategoria = (c: string) => CATEGORIAS.find(([k]) => k === c)?.[1] ?? c;
export const iconoCategoria = (c: string): NombreIcono => CATEGORIAS.find(([k]) => k === c)?.[2] ?? "tienda";

// «Público» del anuncio: toda la zona o un distrito de Lima Norte
export const PUBLICOS = ["Lima Norte", "Los Olivos", "Comas", "Independencia", "San Martín de Porres", "Puente Piedra", "Carabayllo"];

export const ESTADO_SOLICITUD: Record<EstadoSolicitud, [string, string]> = {
  pendiente: ["Pendiente", "bg-ambar/15 text-[#8A5A00]"], respondida: ["Respondida", "bg-indigo-suave text-indigo"],
  aceptada: ["Aceptada", "bg-menta-fondo text-menta-texto"], rechazada: ["Rechazada", "bg-rojo/10 text-rojo"],
  cerrada: ["Cerrada", "bg-arena text-tinta"], cancelada: ["Cancelada", "bg-arena text-tinta-suave"],
};
export const ESTADO_ANUNCIO: Record<EstadoAnuncio, [string, string]> = {
  borrador: ["Borrador", "bg-arena text-tinta"], en_revision: ["En revisión", "bg-ambar/15 text-[#8A5A00]"],
  activo: ["Activo", "bg-menta-fondo text-menta-texto"], rechazado: ["Rechazado", "bg-rojo/10 text-rojo"],
  finalizado: ["Finalizado", "bg-arena text-tinta-suave"],
};

const redondear = (x: number) => Math.round(x * 100) / 100;

export function comision(monto: number, pct = COMISION_PCT): number {
  return redondear((monto * pct) / 100);
}

export function minimoAnuncio(semanas: number, minimoSemanal = MINIMO_SEMANAL): number {
  return redondear(minimoSemanal * semanas);
}

export function erroresAnuncio(titulo: string, semanas: number, presupuesto: number): Record<string, string> {
  const e: Record<string, string> = {};
  if (titulo.trim().length < 3) e.titulo = "Escribe un título de al menos 3 caracteres";
  if (!(semanas >= 1 && semanas <= 8)) e.semanas = "La duración va de 1 a 8 semanas";
  else if (!(presupuesto >= minimoAnuncio(semanas))) {
    e.presupuesto = `El mínimo es S/ ${minimoAnuncio(semanas)} para ${semanas} ${semanas === 1 ? "semana" : "semanas"} (S/ ${MINIMO_SEMANAL} por semana)`;
  }
  return e;
}

export function ctr(impresiones: number, clics: number): string {
  return impresiones ? `${((clics / impresiones) * 100).toFixed(1).replace(".", ",")}%` : "—";
}

export function fechaCorta(iso: string | null): string {
  if (!iso) return "—";
  const [, m, d] = iso.slice(0, 10).split("-");
  return `${d}/${m}`;
}

export const hoyLima = () => new Date(Date.now() - 5 * 3600 * 1000).toISOString().slice(0, 10);
