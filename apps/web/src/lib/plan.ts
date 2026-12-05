// Tipos y reglas de presentación del plan (HU-013 a HU-016). Contrato: contracts/openapi/gateway-v1.yaml
import type { P } from "./analisis";

export type Accion = {
  id: string;
  descripcion: string;
  semana: number;
  costo_estimado: number;
  canal: string;
  p: P;
  promocion_id: string | null;
  completada: boolean;
};
export type Plan = {
  id: string;
  analisis_id: string;
  estado: "borrador" | "aprobado" | "archivado";
  version: number;
  objetivo: string;
  pedidos_meta: number | null;
  estrategias: { p: P; descripcion: string }[];
  acciones: Accion[];
  origen: "generado" | "ajustado" | "regenerado" | null;
  motivo_ajuste: string | null;
  generado_at: string | null;
  aprobado_at: string | null;
  regeneraciones_restantes_hoy: number;
  puede_exportar: boolean;
  generando: boolean;
  demorado: boolean;
  error_codigo: string | null;
  presupuesto_mensual: number;
  inversion_total: number;
};
export type Inversion = {
  monto_total: number;
  pct_capital: number;
  tope: number;
  capital: number;
  distribucion: { canal: string; monto: number }[];
  retorno_min: number;
  retorno_max: number;
  retorno_por_semana: number[];
  aviso: string;
};
export type TipoPromocion = "precio" | "temporada" | "clientes_nuevos";
export type Promocion = {
  id: string;
  titulo: string;
  justificacion: string;
  tipo: TipoPromocion;
  costo_estimado: number;
  basada_en_resenas: boolean;
  en_plan: boolean;
};

// Colores del cronograma tal como la pantalla 13 de referencia
export const P_PLAN: Record<P, { nombre: string; barra: string; color: string }> = {
  producto: { nombre: "Producto", barra: "bg-menta", color: "#1F8A70" },
  precio: { nombre: "Precio", barra: "bg-terracota", color: "#C2410C" },
  plaza: { nombre: "Plaza", barra: "bg-indigo", color: "#2D2A6E" },
  promocion: { nombre: "Promoción", barra: "bg-ambar", color: "#F5A524" },
};

export const AJUSTES: [string, string][] = [
  ["menos_presupuesto", "Menos presupuesto"],
  ["mas_rapido", "Más rápido"],
  ["sin_delivery", "Sin delivery"],
  ["otro_objetivo", "Otro objetivo"],
];

export const TIPOS: [TipoPromocion | "todas", string][] = [
  ["todas", "Todas"],
  ["precio", "Por precio"],
  ["temporada", "Por temporada"],
  ["clientes_nuevos", "Para clientes nuevos"],
];

export const COLORES_DONA = ["#2D2A6E", "#C2410C", "#1F8A70", "#F5A524", "#5E5C6E", "#D93A3F"];

export const ERRORES_PLAN: Record<string, string> = {
  "PLN-IA": "La IA respondió con un formato inválido dos veces.",
  "PLN-500": "Ocurrió un problema inesperado al armar tu plan.",
};

const MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"];

/** Fecha en Lima (UTC−5, sin horario de verano) como [año, mes 0-11, día]. */
function lima(iso: string): [number, number, number] {
  const d = new Date(new Date(iso).getTime() - 5 * 3600 * 1000);
  return [d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()];
}

export function mesDe(iso: string | null): string {
  return iso ? MESES[lima(iso)[1]] : MESES[lima(new Date().toISOString())[1]];
}

/** «Generado hoy», «Generado ayer» o «Generado el 3 de diciembre». */
export function generadoTexto(iso: string | null, ahora: Date = new Date()): string {
  if (!iso) return "";
  const [a, m, d] = lima(iso);
  const hoy = lima(ahora.toISOString());
  const ayer = lima(new Date(ahora.getTime() - 86400000).toISOString());
  if (a === hoy[0] && m === hoy[1] && d === hoy[2]) return "Generado hoy";
  if (a === ayer[0] && m === ayer[1] && d === ayer[2]) return "Generado ayer";
  return `Generado el ${d} de ${MESES[m].toLowerCase()}`;
}

export type FilaCronograma = { p: P; nombre: string; semanas: Accion[][] };

/** Filas del cronograma: una por estrategia (en su orden) y «Promoción» si se agregaron promociones (HU-016 esc. 2). */
export function cronograma(plan: Pick<Plan, "estrategias" | "acciones">): FilaCronograma[] {
  const ps: P[] = plan.estrategias.map((e) => e.p);
  if (plan.acciones.some((a) => a.p === "promocion") && !ps.includes("promocion")) ps.push("promocion");
  return ps.map((p) => ({
    p,
    nombre: P_PLAN[p].nombre,
    semanas: [1, 2, 3, 4].map((s) => plan.acciones.filter((a) => a.p === p && a.semana === s)),
  }));
}

export type Segmento = { canal: string; monto: number; desde: number; hasta: number; color: string };

/** Segmentos de la dona de inversión (fracciones 0..1). */
export function segmentos(distribucion: { canal: string; monto: number }[]): Segmento[] {
  const total = distribucion.reduce((s, d) => s + d.monto, 0);
  let acum = 0;
  return distribucion.map((d, i) => {
    const desde = total ? acum / total : 0;
    acum += d.monto;
    return { canal: d.canal, monto: d.monto, desde, hasta: total ? acum / total : 0, color: COLORES_DONA[i % COLORES_DONA.length] };
  });
}

/** Arco SVG de una dona centrada en (c, c) con radio r, de la fracción a a la b. */
export function arco(a: number, b: number, c: number, r: number): string {
  if (b - a >= 0.9999) b = a + 0.9999;
  const punto = (f: number) => [c + r * Math.sin(2 * Math.PI * f), c - r * Math.cos(2 * Math.PI * f)].map((x) => x.toFixed(2)).join(" ");
  return `M ${punto(a)} A ${r} ${r} 0 ${b - a > 0.5 ? 1 : 0} 1 ${punto(b)}`;
}

export function textoRestantes(n: number): string {
  if (n <= 0) return "Llegaste al límite diario de regeneraciones";
  return n === 1 ? "Te queda 1 cambio hoy" : `Te quedan ${n} cambios hoy`;
}

export function pct(n: number): string {
  return `${Number.isInteger(n) ? n : n.toFixed(1)}`.replace(".", ",") + "%";
}

export const CLAVE_AVISO = "rumbo_aviso_plan";
