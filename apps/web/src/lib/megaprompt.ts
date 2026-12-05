// Opciones y utilidades de la exportación del megaprompt (HU-017, HU-018). Contrato: MegapromptIn / Megaprompt
export type Megaprompt = {
  id: string | null;
  plan_id: string;
  ia_destino: string;
  tarea: string;
  secciones: string[];
  contenido_md: string;
  palabras: number;
  created_at: string | null;
};

export const IAS: [string, string][] = [["generico", "Genérico"], ["chatgpt", "ChatGPT"], ["gemini", "Gemini"], ["claude", "Claude"]];
export const SECCIONES: [string, string][] = [
  ["perfil", "Perfil del negocio"],
  ["posicionamiento", "Posicionamiento"],
  ["analisis_4p", "Análisis 4P"],
  ["plan", "Plan y cronograma"],
  ["presupuesto", "Presupuesto"],
];
export const TAREAS: [string, string][] = [
  ["calendario", "Crear calendario de publicaciones"],
  ["copys", "Escribir textos para anuncios"],
  ["plan_accion", "Detallar el plan de acción"],
];

export function nombreIA(codigo: string): string {
  return IAS.find(([c]) => c === codigo)?.[1] ?? codigo;
}

/** megaprompt-rumbo-2026-12-04.md */
export function nombreArchivo(iso: string | null): string {
  return `megaprompt-rumbo-${(iso ?? new Date().toISOString()).slice(0, 10)}.md`;
}

/** Separa el texto en líneas y marca los títulos «# …» para pintarlos en terracota en la vista previa. */
export function lineas(md: string): { texto: string; titulo: boolean }[] {
  return md.replace(/\n$/, "").split("\n").map((texto) => ({ texto, titulo: texto.startsWith("# ") }));
}

export function palabrasTexto(n: number): string {
  return `${n.toLocaleString("en-US")} palabra${n === 1 ? "" : "s"}`;
}
