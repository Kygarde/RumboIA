// HU-027 Configuración: perfil, datos del negocio y eliminación de cuenta.
import { leerMonto, MONTO_INVALIDO, OBLIGATORIO, type ErroresCampo, type Negocio } from "./onboarding";

export type FormNegocio = { nombre: string; distrito: string; capital: string };

/** Mismo criterio que el backend (normalizar_email): sin espacios y en minúsculas. */
export function confirmacionValida(escrito: string, email: string): boolean {
  return escrito.trim().toLowerCase() === email.trim().toLowerCase() && escrito.trim() !== "";
}

export function validarNombre(nombre: string): string | null {
  const n = nombre.trim();
  if (!n) return OBLIGATORIO;
  if (n.length < 2) return "Escribe al menos 2 letras";
  if (n.length > 120) return "Máximo 120 caracteres";
  return null;
}

export function formDesdeNegocio(n: Negocio): FormNegocio {
  return { nombre: n.nombre ?? "", distrito: n.distrito ?? "", capital: n.finanzas ? String(n.finanzas.capital) : "" };
}

export function validarNegocio(f: FormNegocio, presupuesto: number): ErroresCampo {
  const e: ErroresCampo = {};
  if (!f.nombre.trim()) e.nombre = OBLIGATORIO;
  if (!f.distrito) e.distrito = OBLIGATORIO;
  const c = leerMonto(f.capital);
  if (c === null) e.capital = MONTO_INVALIDO;
  else if (presupuesto > c) e.capital = "Tu capital no puede ser menor que tu presupuesto mensual";
  return e;
}

/** Qué partes cambiaron: decide si llamar a PUT /negocio, a PUT /negocio/finanzas o a ninguno. */
export function cambiosNegocio(n: Negocio, f: FormNegocio): { perfil: boolean; finanzas: boolean } {
  const perfil = f.nombre.trim() !== (n.nombre ?? "") || f.distrito !== (n.distrito ?? "");
  const finanzas = n.finanzas !== null && leerMonto(f.capital) !== n.finanzas.capital;
  return { perfil, finanzas };
}
