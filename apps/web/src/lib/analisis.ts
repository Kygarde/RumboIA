// Tipos y reglas de presentación del análisis (HU-009 a HU-012). Contrato: contracts/openapi/gateway-v1.yaml
export type EstadoAnalisis = {
  id: string;
  estado: "pendiente" | "escaneando" | "analizando" | "completado" | "fallido";
  progreso_pct: number;
  etapas: { nombre: string; estado: "hecha" | "en_curso" | "pendiente"; detalle: string }[];
  competidores_encontrados: number;
  error_codigo: string | null;
  radio_km: number;
  fuente: "maps_grounding" | "dataset_semilla" | null;
  centro_lat: number;
  centro_lng: number;
};
export type Amenaza = "alta" | "media" | "baja";
export type Competidor = {
  id: string;
  nombre: string;
  lat: number | null;
  lng: number | null;
  distancia_km: number;
  precio_promedio: number | null;
  calificacion: number | null;
  num_resenas: number | null;
  amenaza: Amenaza;
  fuente_url?: string | null; // ADR-027: enlace de Google Maps (atribución obligatoria de Google)
};
export type Cuadrante = "premium" | "valor" | "economico" | "riesgo";
export type Posicionamiento = {
  x_precio: number;
  y_calidad: number;
  cuadrante: Cuadrante;
  lectura: string;
  es_referencial: boolean;
  competidores: { x: number; y: number }[];
};
export type P = "producto" | "precio" | "plaza" | "promocion";
export type DiagnosticoP = { p: P; puntaje: number; hallazgos: { texto: string; evidencia: string }[] };

export const EN_CURSO = new Set(["pendiente", "escaneando", "analizando"]);

export const AMENAZA: Record<Amenaza, { etiqueta: string; color: string; clase: string }> = {
  alta: { etiqueta: "Amenaza alta", color: "#D93A3F", clase: "bg-rojo/10 text-rojo" },
  media: { etiqueta: "Media", color: "#F5A524", clase: "bg-ambar/15 text-[#9A5B00]" },
  baja: { etiqueta: "Baja", color: "#1F8A70", clase: "bg-menta-fondo text-menta-texto" },
};

export const CUADRANTE: Record<Cuadrante, { nombre: string; gama: string }> = {
  premium: { nombre: "Premium", gama: "Gama alta" },
  valor: { nombre: "Valor", gama: "Gama media" },
  economico: { nombre: "Económico", gama: "Gama económica" },
  riesgo: { nombre: "Riesgo", gama: "Precio alto sin respaldo" },
};

export const P_INFO: Record<P, { nombre: string; color: string; barra: string; texto: string }> = {
  producto: { nombre: "Producto", color: "#1F8A70", barra: "bg-menta", texto: "text-menta-texto" },
  precio: { nombre: "Precio", color: "#2D2A6E", barra: "bg-indigo", texto: "text-indigo" },
  plaza: { nombre: "Plaza", color: "#F5A524", barra: "bg-ambar", texto: "text-[#B86E00]" },
  promocion: { nombre: "Promoción", color: "#C2410C", barra: "bg-terracota", texto: "text-terracota" },
};

export const ERRORES: Record<string, string> = {
  "ANL-504": "El servicio de búsqueda no respondió. Tus datos están guardados.",
  "ANL-IA": "La IA respondió con un formato inválido dos veces. Tus datos están guardados.",
  "ANL-500": "Ocurrió un problema inesperado. Tus datos están guardados.",
};

export function km(n: number): string {
  return `${Number.isInteger(n) ? n : n.toFixed(1)}`.replace(".", ",") + " km";
}

/** Opciones para ampliar el radio cuando no hay competidores (HU-009 esc. 2): siguientes valores, máx. 10 km. */
export function radiosMayores(actual: number): number[] {
  return [1, 2, 3, 5, 10].filter((r) => r > actual).slice(0, 3);
}
