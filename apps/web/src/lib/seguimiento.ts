// Tipos y reglas de presentación del seguimiento (HU-019). Contrato: contracts/openapi/gateway-v1.yaml · Seguimiento
export type Seguimiento = {
  plan_id: string;
  pedidos: number;
  pedidos_meta: number;
  ventas_total: number;
  avance_pct: number;
  semana_actual: number;
  terminado: boolean;
  inicio: string;
  fin: string;
  inversion_usada: number;
  inversion_total: number;
  serie: { semana: number; real: number | null; meta: number }[];
  sugerencia: string | null;
  estrategia_principal: string | null;
  recientes: { id: string; monto: number; fecha: string; producto: string | null }[];
};

export const MONTO_INVALIDO = "Ingresa un monto mayor a 0";

/** HU-019 esc. 3 también en el navegador: mayor a 0 y con hasta 2 decimales. */
export function validarMonto(texto: string): string | null {
  const t = texto.trim().replace(",", ".");
  if (!/^\d+(\.\d{1,2})?$/.test(t) || Number(t) <= 0) return MONTO_INVALIDO;
  return null;
}

/** Tope redondo del eje Y y sus marcas (de 4 a 5 líneas como la pantalla 19). */
export function ejeY(maximo: number): { tope: number; marcas: number[] } {
  const paso = maximo <= 20 ? 5 : maximo <= 50 ? 10 : maximo <= 100 ? 20 : Math.ceil(maximo / 50) * 10;
  const tope = Math.max(paso, Math.ceil(maximo / paso) * paso);
  const marcas: number[] = [];
  for (let v = 0; v <= tope; v += paso) marcas.push(v);
  return { tope, marcas };
}

/** Puntos de una serie en un lienzo de ancho × alto (x reparte las 4 semanas; y va de abajo hacia arriba). */
export function puntos(valores: (number | null)[], ancho: number, alto: number, tope: number, margen = 40): [number, number][] {
  const paso = (ancho - 2 * margen) / (valores.length - 1 || 1);
  const out: [number, number][] = [];
  valores.forEach((v, i) => {
    if (v !== null) out.push([margen + i * paso, alto - (v / (tope || 1)) * alto]);
  });
  return out;
}

export function fechaCorta(iso: string): string {
  const [a, m, d] = iso.slice(0, 10).split("-").map(Number);
  const meses = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"];
  return `${d} ${meses[m - 1]} ${a}`;
}
