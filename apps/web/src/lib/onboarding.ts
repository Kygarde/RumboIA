// Onboarding (HU-005 a HU-008). Mismas reglas que el backend (services/negocio/app/services/reglas.py)
// para validar en vivo; el servidor vuelve a validar todo.

export type Finanzas = { capital: number; presupuesto_mensual: number; objetivo: Objetivo };
export type Zona = { lat: number | null; lng: number | null; radio_km: number; distrito_respaldo: string | null };
export type Negocio = {
  id: string;
  nombre: string | null;
  rubro: string;
  distrito: string | null;
  antiguedad: string | null;
  canales: string[];
  onboarding_paso: number;
  onboarding_completado: boolean;
  productos: number;
  finanzas: Finanzas | null;
  zona: Zona | null;
};
export type Producto = {
  id: string;
  nombre: string;
  costo: number;
  precio: number;
  margen_pct: number;
  a_perdida: boolean;
  foto_url: string | null;
};
export type Objetivo = "primeras_ventas" | "clientes_frecuentes" | "subir_precio";

export const OBLIGATORIO = "Este dato es obligatorio";
export const MONTO_INVALIDO = "Ingresa un monto válido en soles";

export const PASOS = ["Tu negocio", "Tus productos", "Tu capital y tu meta", "Tu zona de competencia"] as const;

export const ANTIGUEDADES: [string, string][] = [
  ["menos_1_anio", "Menos de 1 año"],
  ["1_a_3_anios", "De 1 a 3 años"],
  ["mas_3_anios", "Más de 3 años"],
];

export const CANALES: [string, string][] = [
  ["instagram", "Instagram"],
  ["whatsapp", "WhatsApp"],
  ["ferias", "Ferias"],
  ["tienda", "Tienda física"],
  ["delivery", "Apps de delivery"],
];

export const OBJETIVOS: [Objetivo, string][] = [
  ["primeras_ventas", "Mis primeras ventas"],
  ["clientes_frecuentes", "Más clientes frecuentes"],
  ["subir_precio", "Subir mi precio"],
];

export const DISTRITOS = [
  "Ancón", "Ate", "Barranco", "Breña", "Carabayllo", "Chaclacayo", "Chorrillos", "Cieneguilla", "Comas",
  "El Agustino", "Independencia", "Jesús María", "La Molina", "La Victoria", "Lima", "Lince", "Los Olivos",
  "Lurigancho", "Lurín", "Magdalena del Mar", "Miraflores", "Pachacámac", "Pucusana", "Pueblo Libre",
  "Puente Piedra", "Punta Hermosa", "Punta Negra", "Rímac", "San Bartolo", "San Borja", "San Isidro",
  "San Juan de Lurigancho", "San Juan de Miraflores", "San Luis", "San Martín de Porres", "San Miguel",
  "Santa Anita", "Santa María del Mar", "Santa Rosa", "Santiago de Surco", "Surquillo", "Villa El Salvador",
  "Villa María del Triunfo", "Callao", "Bellavista", "Carmen de la Legua", "La Perla", "La Punta", "Ventanilla",
  "Mi Perú",
].sort((a, b) => a.localeCompare(b, "es"));

export const RADIO_MIN = 0.5;
export const RADIO_MAX = 10;
export const CENTRO_LIMA: [number, number] = [-12.0464, -77.0428];

/** Paso donde se retoma (HU-005 esc. 3): el último paso guardado, con sus datos precargados (mínimo 1, máximo 4). */
export function pasoParaRetomar(n: Pick<Negocio, "onboarding_paso">): number {
  return Math.min(Math.max(n.onboarding_paso, 1), 4);
}

/** "S/ 1,500.50", "1500", "1 500" → 1500.5. Devuelve null si no es un monto válido en soles (≥ 0, máx. 2 decimales). */
export function leerMonto(texto: string): number | null {
  const limpio = texto.replace(/s\/\s*/i, "").replace(/[,\s]/g, "").trim();
  if (!/^\d+(\.\d{1,2})?$/.test(limpio)) return null;
  const n = Number(limpio);
  return Number.isFinite(n) && n <= 9_999_999_999.99 ? n : null;
}

export function soles(n: number): string {
  return "S/ " + n.toLocaleString("en-US", { minimumFractionDigits: 0, maximumFractionDigits: 2 });
}

/** Igual a la columna generada negocio.productos.margen_pct. */
export function margenPct(costo: number, precio: number): number | null {
  if (!(precio > 0) || !(costo >= 0)) return null;
  return Math.round(((precio - costo) / precio) * 10000) / 100;
}

export function limitarRadio(r: number): number {
  if (!Number.isFinite(r)) return RADIO_MIN;
  return Math.min(RADIO_MAX, Math.max(RADIO_MIN, Math.round(r * 2) / 2));
}

export type ErroresCampo = Partial<Record<string, string>>;

export function validarPerfil(p: { nombre: string; distrito: string; antiguedad: string; canales: string[] }): ErroresCampo {
  const e: ErroresCampo = {};
  if (!p.nombre.trim()) e.nombre = OBLIGATORIO;
  if (!p.distrito) e.distrito = OBLIGATORIO;
  if (!p.antiguedad) e.antiguedad = OBLIGATORIO;
  if (p.canales.length === 0) e.canales = "Elige al menos un canal";
  return e;
}

export function validarFinanzas(capital: string, presupuesto: number, objetivo: string): ErroresCampo {
  const e: ErroresCampo = {};
  const c = leerMonto(capital);
  if (c === null) e.capital = MONTO_INVALIDO;
  else if (presupuesto > c) e.presupuesto_mensual = "El presupuesto no puede superar tu capital";
  if (!objetivo) e.objetivo = "Elige qué quieres lograr primero";
  return e;
}
